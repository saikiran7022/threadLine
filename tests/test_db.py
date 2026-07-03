"""Tests for pipeline/db.py — schema init, upserts, and dedup behavior.

All tests operate against a throwaway sqlite file under tmp_path; nothing
under data/ is touched.
"""
from __future__ import annotations

import json
import sqlite3

import pipeline.db as db


def _case(id_="case-1", **overrides) -> dict:
    rec = {
        "id": id_,
        "title": "A stalled case",
        "era": "1990s",
        "status": "stalled",
        "score": 42,
        "from": "physics",
        "unlocks": ["biology"],
        "blurb": "blurb text",
        "then": "then text",
        "blocker": "compute",
        "blockerType": "compute",
        "unlock": "GPUs",
        "now": "now text",
        "impact": [["10x", "faster"]],
        "diff": [["speed", "slow", "fast"]],
        "source_url": "https://example.com",
        "confidence": 0.9,
    }
    rec.update(overrides)
    return rec


def _paper(id_="arxiv:1234.5678", **overrides) -> dict:
    rec = {
        "id": id_,
        "title": "A Paper Title",
        "abstract": "An abstract.",
        "source": "arxiv",
        "url": "https://arxiv.org/abs/1234.5678",
        "published": "2026-01-01",
    }
    rec.update(overrides)
    return rec


# --------------------------------------------------------------------------- #
# init_db
# --------------------------------------------------------------------------- #

class TestInitDb:
    def test_creates_all_tables(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        conn = sqlite3.connect(str(dbp))
        try:
            tables = {
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        finally:
            conn.close()
        for expected in ("cases", "papers", "capabilities", "signals", "runs"):
            assert expected in tables

    def test_idempotent_rerun(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        db.init_db(dbp)  # must not raise, schema unchanged

        conn = sqlite3.connect(str(dbp))
        try:
            tables_after = sorted(
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            )
        finally:
            conn.close()
        assert "cases" in tables_after
        assert "signals" in tables_after


# --------------------------------------------------------------------------- #
# upsert_case
# --------------------------------------------------------------------------- #

class TestUpsertCase:
    def test_insert_then_update_keeps_single_row(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case(title="Original title", score=10))
            db.upsert_case(conn, _case(title="Updated title", score=99))

            rows = conn.execute("SELECT * FROM cases WHERE id=?", ("case-1",)).fetchall()
            assert len(rows) == 1
            assert rows[0]["title"] == "Updated title"
            assert rows[0]["score"] == 99

    def test_total_row_count_stable_across_reruns(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_case(conn, _case())
            db.upsert_case(conn, _case())
            n = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
        assert n == 1


# --------------------------------------------------------------------------- #
# upsert_paper / insert_capability
# --------------------------------------------------------------------------- #

class TestPapersAndCapabilities:
    def test_upsert_paper_round_trip(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper())
            row = conn.execute(
                "SELECT * FROM papers WHERE id=?", ("arxiv:1234.5678",)
            ).fetchone()
            assert row is not None
            assert row["title"] == "A Paper Title"
            assert row["source"] == "arxiv"

    def test_upsert_paper_ignores_duplicate(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper(title="First"))
            db.upsert_paper(conn, _paper(title="Second"))  # INSERT OR IGNORE
            n = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
            title = conn.execute("SELECT title FROM papers WHERE id=?", ("arxiv:1234.5678",)).fetchone()[0]
        assert n == 1
        assert title == "First"

    def test_insert_capability_round_trip(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper())
            cap_id = db.insert_capability(
                conn,
                "arxiv:1234.5678",
                {
                    "capability": "does a thing",
                    "blocker_classes": ["compute"],
                    "maturity": 0.5,
                    "confidence": 0.8,
                    "field": "physics",
                },
            )
            row = conn.execute(
                "SELECT * FROM capabilities WHERE id=?", (cap_id,)
            ).fetchone()
        assert row is not None
        assert row["description"] == "does a thing"
        assert row["paper_id"] == "arxiv:1234.5678"


# --------------------------------------------------------------------------- #
# upsert_signal — dedup behavior (regression test for duplicate-signals bug)
# --------------------------------------------------------------------------- #

class TestUpsertSignal:
    def test_pipeline_signal_with_resolved_paper_dedups(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_paper(conn, _paper())
            sig = {
                "caseId": "case-1",
                "headline": "New capability appears",
                "delta": 5,
                "date": "JUN 13",
                "provenance": "pipeline",
                "scores": {"judge": 0.7, "extraction_confidence": 0.6},
                "sources": [],
            }
            db.upsert_signal(conn, sig, paper_id="arxiv:1234.5678")
            db.upsert_signal(conn, sig, paper_id="arxiv:1234.5678")
            db.upsert_signal(conn, sig, paper_id="arxiv:1234.5678")
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 1

    def test_seed_signal_dedups_across_reruns(self, tmp_path):
        """Seed-provenance signals (paper_id often absent) must also dedup."""
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            sig = {
                "caseId": "case-1",
                "headline": "A curated seed signal",
                "delta": 3,
                "date": "MAY 1",
                "provenance": "seed",
                "scores": {},
                "sources": [],
            }
            db.upsert_signal(conn, sig, paper_id=None)
            db.upsert_signal(conn, sig, paper_id=None)
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 1

    def test_pipeline_signal_with_unresolved_paper_dedups(self, tmp_path):
        """Pipeline signal whose source paper couldn't be resolved (paper_id=None)."""
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            sig = {
                "caseId": "case-1",
                "headline": "Unresolved-paper pipeline signal",
                "delta": 1,
                "date": "JUL 1",
                "provenance": "pipeline",
                "scores": {},
                "sources": [],
            }
            db.upsert_signal(conn, sig, paper_id=None)
            db.upsert_signal(conn, sig, paper_id=None)
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 1

    def test_different_headlines_are_distinct_rows(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_signal(
                conn,
                {"caseId": "case-1", "headline": "Headline A", "provenance": "seed", "scores": {}},
                paper_id=None,
            )
            db.upsert_signal(
                conn,
                {"caseId": "case-1", "headline": "Headline B", "provenance": "seed", "scores": {}},
                paper_id=None,
            )
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 2

    def test_update_refreshes_score_on_rerun(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            base = {"caseId": "case-1", "headline": "Same headline", "provenance": "seed"}
            db.upsert_signal(conn, {**base, "scores": {"judge": 0.1}}, paper_id=None)
            db.upsert_signal(conn, {**base, "scores": {"judge": 0.9}}, paper_id=None)
            row = conn.execute(
                "SELECT judge_score FROM signals WHERE headline=?", ("Same headline",)
            ).fetchone()
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 1
        assert row["judge_score"] == 0.9

    def test_update_refreshes_taxonomy_and_sources_on_rerun(self, tmp_path):
        """Regression: taxonomy_json/sources_json used to be dropped on UPDATE."""
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_paper(conn, _paper())
            base = {
                "caseId": "case-1",
                "headline": "Taxonomy refresh headline",
                "provenance": "pipeline",
                "scores": {"judge": 0.5},
            }
            db.upsert_signal(
                conn,
                {**base, "taxonomy": {"v": 1}, "sources": [{"url": "https://a"}]},
                paper_id="arxiv:1234.5678",
            )
            db.upsert_signal(
                conn,
                {**base, "taxonomy": {"v": 2}, "sources": [{"url": "https://b"}]},
                paper_id="arxiv:1234.5678",
            )
            row = conn.execute(
                "SELECT taxonomy_json, sources_json FROM signals WHERE headline=?",
                ("Taxonomy refresh headline",),
            ).fetchone()
            n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        assert n == 1
        assert json.loads(row["taxonomy_json"]) == {"v": 2}
        assert json.loads(row["sources_json"]) == [{"url": "https://b"}]

    def test_unresolved_then_resolved_paper_merges_into_one_row(self, tmp_path):
        """Regression: a signal first inserted with paper_id=None (source paper
        not yet ingested) must be updated in place -- not duplicated -- once a
        rerun resolves the same signal's paper_id.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_paper(conn, _paper())
            sig = {
                "caseId": "case-1",
                "headline": "Signal whose paper resolves later",
                "provenance": "pipeline",
                "scores": {"judge": 0.4},
            }
            db.upsert_signal(conn, sig, paper_id=None)
            db.upsert_signal(conn, sig, paper_id="arxiv:1234.5678")

            rows = conn.execute(
                "SELECT id, paper_id FROM signals WHERE headline=?",
                ("Signal whose paper resolves later",),
            ).fetchall()
        assert len(rows) == 1
        assert rows[0]["paper_id"] == "arxiv:1234.5678"

    def test_resolved_paper_does_not_merge_into_different_resolved_paper(self, tmp_path):
        """The reverse direction is NOT merged: an already-resolved paper_id
        changing to a different resolved id should remain a distinct row.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            db.upsert_paper(conn, _paper())
            db.upsert_paper(conn, _paper(id_="arxiv:9999.0001", title="Another paper"))
            sig = {
                "caseId": "case-1",
                "headline": "Signal with a resolved paper",
                "provenance": "pipeline",
                "scores": {"judge": 0.4},
            }
            db.upsert_signal(conn, sig, paper_id="arxiv:1234.5678")
            db.upsert_signal(conn, sig, paper_id="arxiv:9999.0001")

            n = conn.execute(
                "SELECT COUNT(*) FROM signals WHERE headline=?",
                ("Signal with a resolved paper",),
            ).fetchone()[0]
        assert n == 2
