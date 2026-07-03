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

    def test_mined_schema_case_falls_back_to_field_and_why_stalled(self, tmp_path):
        """Regression: mined-schema cases (field/why_stalled/impactScore/stalled,
        no from/blurb/blocker/then/diff/impact) must not be served with a null
        from_field and blank blurb -- this mirrors the o.from||o.field,
        o.blurb||o.why_stalled fallback contract that site/index.html's
        normalizeCase() and pipeline/build_site.py already apply.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        mined = {
            "id": "mined-case-1",
            "title": "A mined case",
            "stalled": "2010s",
            "field": "Energy",
            "impactScore": 77,
            "why_stalled": "Explanation of why this stalled.",
        }
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, mined)
            row = conn.execute(
                "SELECT * FROM cases WHERE id=?", ("mined-case-1",)
            ).fetchone()
        assert row["from_field"] == "Energy"
        assert row["blurb"] == "Explanation of why this stalled."

    def test_curated_schema_case_unaffected_by_mined_fallback(self, tmp_path):
        """A fully-populated curated-schema case must keep using its own
        from/blurb values, not the (absent) field/why_stalled fallback keys.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_case(conn, _case())
            row = conn.execute("SELECT * FROM cases WHERE id=?", ("case-1",)).fetchone()
        assert row["from_field"] == "physics"
        assert row["blurb"] == "blurb text"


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

    def test_upsert_paper_updates_in_place_keeps_single_row(self, tmp_path):
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper(title="First"))
            db.upsert_paper(conn, _paper(title="Second"))  # real UPSERT, not IGNORE
            n = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
            title = conn.execute("SELECT title FROM papers WHERE id=?", ("arxiv:1234.5678",)).fetchone()[0]
        assert n == 1
        assert title == "Second"

    def test_upsert_paper_enriches_blank_stub_with_fuller_data(self, tmp_path):
        """Regression: migrate.py's signals-import section stub-inserts a
        paper with a blank abstract/published_date before that paper_id is
        ever imported with full metadata elsewhere. A later upsert with the
        fuller record must enrich the row, not be silently ignored.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper(abstract="", published=""))
            db.upsert_paper(conn, _paper(abstract="A full abstract.", published="2026-02-02"))
            row = conn.execute(
                "SELECT abstract, published_date FROM papers WHERE id=?",
                ("arxiv:1234.5678",),
            ).fetchone()
            n = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        assert n == 1
        assert row["abstract"] == "A full abstract."
        assert row["published_date"] == "2026-02-02"

    def test_upsert_paper_blank_stub_does_not_erase_existing_good_data(self, tmp_path):
        """A later blank-stub upsert (e.g. another stub-insert pass) must not
        clobber previously-set good data with blanks."""
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper(abstract="A full abstract.", published="2026-02-02"))
            db.upsert_paper(conn, _paper(abstract="", published=""))
            row = conn.execute(
                "SELECT abstract, published_date FROM papers WHERE id=?",
                ("arxiv:1234.5678",),
            ).fetchone()
        assert row["abstract"] == "A full abstract."
        assert row["published_date"] == "2026-02-02"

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

    def test_insert_capability_dedups_on_paper_id_even_with_different_description(self, tmp_path):
        """Regression: insert_capability used to dedup on (paper_id,
        description), so a re-extraction with different wording for the same
        paper (LLM non-determinism, prompt/model change, reprocessing) would
        miss the lookup and insert a duplicate row. paper_id alone is the
        real natural key -- extract.py emits exactly one capability per
        paper.
        """
        dbp = tmp_path / "t.db"
        db.init_db(dbp)
        with db.conn_ctx(dbp) as conn:
            db.upsert_paper(conn, _paper())
            db.insert_capability(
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
            db.insert_capability(
                conn,
                "arxiv:1234.5678",
                {
                    "capability": "does a slightly reworded thing",
                    "blocker_classes": ["compute", "data"],
                    "maturity": 0.6,
                    "confidence": 0.9,
                    "field": "physics",
                },
            )
            rows = conn.execute(
                "SELECT * FROM capabilities WHERE paper_id=?", ("arxiv:1234.5678",)
            ).fetchall()
        assert len(rows) == 1
        assert rows[0]["description"] == "does a slightly reworded thing"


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
