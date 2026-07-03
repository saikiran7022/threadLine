"""Tests for pipeline/migrate.py against fixture JSON files matching the
*real* extract.py schema (source_id/source_title/source_url/published).

These are the regression tests for:
  - the field-name-mismatch bug (migrate.py was looking up arxiv_id/paper_id/id
    instead of source_id, silently dropping every capability)
  - the rerun-idempotency claim in migrate.py's docstring ("safe to rerun")

No files under data/ are touched — everything runs against tmp_path fixtures
with pipeline.migrate.DATA monkeypatched.
"""
from __future__ import annotations

import json

import pipeline.migrate as migrate_mod


def _write_json(path, obj):
    path.write_text(json.dumps(obj))


def _setup_data_dir(tmp_path, monkeypatch, *, cases=None, inbox=None,
                     processed=None, extracted=None, signals=None):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(migrate_mod, "DATA", data_dir)

    if cases is not None:
        _write_json(data_dir / "cases.json", cases)
    if inbox is not None:
        _write_json(data_dir / "inbox.json", inbox)
    if processed is not None:
        _write_json(data_dir / "processed_capabilities.json", processed)
    if extracted is not None:
        _write_json(data_dir / "extracted_capabilities.json", extracted)
    if signals is not None:
        _write_json(data_dir / "signals.json", signals)
    return data_dir


def _case(id_="case-1"):
    return {
        "id": id_,
        "title": "A stalled case",
        "score": 10,
        "from": "physics",
        "blocker": "compute",
        "blockerType": "compute",
    }


def _extract_style_capability(source_id="arxiv:9999.0001", **overrides):
    """Mirrors the real record shape written by extract.py (rec.update(...))."""
    rec = {
        "capability": "does a new thing",
        "blocker_classes": ["compute"],
        "maturity": 0.6,
        "confidence": 0.85,
        "field": "physics",
        "source_id": source_id,
        "source_url": f"https://arxiv.org/abs/{source_id.split(':')[-1]}",
        "source_title": "A New Paper",
        "published": "2026-01-01",
        "source": "arxiv",
    }
    rec.update(overrides)
    return rec


class TestMigrateCapabilities:
    def test_processed_capabilities_populate_papers_and_capabilities(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        processed = [_extract_style_capability(), _extract_style_capability("arxiv:9999.0002")]
        _setup_data_dir(tmp_path, monkeypatch, processed=processed)

        stats = migrate_mod.run(db_path=str(db_path))

        assert stats["caps"] == 2
        assert stats["papers"] == 2

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        try:
            n_caps = conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0]
            n_papers = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
            titles = [r[0] for r in conn.execute("SELECT title FROM papers").fetchall()]
        finally:
            conn.close()
        assert n_caps == 2
        assert n_papers == 2
        assert "A New Paper" in titles

    def test_extracted_capabilities_queue_populates_capabilities(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        extracted = [_extract_style_capability("arxiv:1111.0001")]
        _setup_data_dir(tmp_path, monkeypatch, extracted=extracted)

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        try:
            n_caps = conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0]
            row = conn.execute(
                "SELECT paper_id, description FROM capabilities"
            ).fetchone()
        finally:
            conn.close()
        assert n_caps == 1
        assert row[0] == "arxiv:1111.0001"
        assert row[1] == "does a new thing"

    def test_entries_without_source_id_are_skipped_not_crashed(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        processed = [{"capability": "orphan, no id fields", "blocker_classes": []}]
        _setup_data_dir(tmp_path, monkeypatch, processed=processed)

        stats = migrate_mod.run(db_path=str(db_path))
        assert stats["caps"] == 0

    def test_rerun_with_reworded_capability_updates_not_duplicates(self, tmp_path, monkeypatch):
        """Regression: insert_capability used to dedup on (paper_id,
        description) instead of paper_id alone, so a rerun of migrate.py
        against a processed_capabilities.json whose wording changed for the
        same paper (LLM non-determinism / prompt change / reprocessing)
        would insert a second row instead of updating the existing one.
        """
        db_path = tmp_path / "t.db"
        processed_v1 = [_extract_style_capability("arxiv:5555.0001", capability="original wording")]
        data_dir = _setup_data_dir(tmp_path, monkeypatch, processed=processed_v1)

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        processed_v2 = [_extract_style_capability("arxiv:5555.0001", capability="reworded capability")]
        _write_json(data_dir / "processed_capabilities.json", processed_v2)
        migrate_mod.run(db_path=str(db_path))

        conn = sqlite3.connect(str(db_path))
        try:
            rows = conn.execute(
                "SELECT description FROM capabilities WHERE paper_id=?",
                ("arxiv:5555.0001",),
            ).fetchall()
        finally:
            conn.close()
        assert len(rows) == 1
        assert rows[0][0] == "reworded capability"

    def test_rerun_is_idempotent_for_capabilities(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        processed = [_extract_style_capability()]
        _setup_data_dir(tmp_path, monkeypatch, processed=processed)

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        n_papers_after_1 = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        conn.close()

        migrate_mod.run(db_path=str(db_path))
        conn = sqlite3.connect(str(db_path))
        n_papers_after_2 = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        conn.close()

        # papers table dedups on primary key regardless of rerun count
        assert n_papers_after_1 == n_papers_after_2 == 1


class TestMigrateMinedSchemaCases:
    def test_mined_schema_case_migrates_with_populated_from_field_and_blurb(self, tmp_path, monkeypatch):
        """Regression: 31% of data/cases.json is 'mined'-schema (field/why_stalled/
        impactScore/stalled, no from/blurb) rather than curated-schema (from/blurb/
        blocker/then/diff/impact). Before the fix, migrate.run() left from_field
        NULL and blurb '' for every such case.
        """
        db_path = tmp_path / "t.db"
        mined_case = {
            "id": "mined-case-1",
            "title": "A mined case",
            "stalled": "2010s",
            "field": "Energy",
            "impactScore": 88,
            "why_stalled": "Stalled because of a scaling blocker.",
        }
        _setup_data_dir(tmp_path, monkeypatch, cases=[mined_case])

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM cases WHERE id=?", ("mined-case-1",)).fetchone()
        conn.close()

        assert row["from_field"] == "Energy"
        assert row["blurb"] == "Stalled because of a scaling blocker."


class TestMigrateCasesPruneStale:
    def test_removed_case_is_deleted_from_db(self, tmp_path, monkeypatch):
        """Regression test: migrate.py used to only upsert cases present in
        cases.json and never delete DB rows for cases removed from the JSON,
        so a case dropped from cases.json (e.g. a dedup cleanup pass) would
        keep being served forever from a persisted DB.
        """
        db_path = tmp_path / "t.db"
        cases = [_case("case-1"), _case("case-2")]
        data_dir = _setup_data_dir(tmp_path, monkeypatch, cases=cases)

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        ids = {r[0] for r in conn.execute("SELECT id FROM cases").fetchall()}
        conn.close()
        assert ids == {"case-1", "case-2"}

        # Drop case-2 from cases.json and rerun.
        _write_json(data_dir / "cases.json", [_case("case-1")])
        migrate_mod.run(db_path=str(db_path))

        conn = sqlite3.connect(str(db_path))
        ids_after = {r[0] for r in conn.execute("SELECT id FROM cases").fetchall()}
        conn.close()
        assert ids_after == {"case-1"}

    def test_removed_case_cascades_signal_deletion(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        cases = [_case("case-1"), _case("case-2")]
        signals = [
            {
                "caseId": "case-2",
                "headline": "Signal for the soon-to-be-removed case",
                "provenance": "seed",
                "sources": [],
            },
        ]
        data_dir = _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals)

        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        n_signals_before = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        conn.close()
        assert n_signals_before == 1

        # Drop case-2 (and its signal) from the JSON files, then rerun.
        _write_json(data_dir / "cases.json", [_case("case-1")])
        _write_json(data_dir / "signals.json", [])
        migrate_mod.run(db_path=str(db_path))

        conn = sqlite3.connect(str(db_path))
        try:
            n_cases = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
            n_signals = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        finally:
            conn.close()
        assert n_cases == 1
        assert n_signals == 0  # cascaded away via ON DELETE CASCADE

    def test_empty_cases_json_does_not_wipe_table(self, tmp_path, monkeypatch):
        """Guard: an empty/corrupted cases.json must not prune every row --
        that would be silent data loss on a truncated file, not a real
        deletion of specific cases."""
        db_path = tmp_path / "t.db"
        cases = [_case("case-1"), _case("case-2")]
        data_dir = _setup_data_dir(tmp_path, monkeypatch, cases=cases)
        migrate_mod.run(db_path=str(db_path))

        _write_json(data_dir / "cases.json", [])
        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        ids = {r[0] for r in conn.execute("SELECT id FROM cases").fetchall()}
        conn.close()
        assert ids == {"case-1", "case-2"}


class TestMigrateSignalsRerunIdempotency:
    def test_full_migrate_rerun_keeps_signal_count_stable(self, tmp_path, monkeypatch):
        """Regression test: migrate.py docstring claims 'safe to rerun', but
        upsert_signal previously only deduped provenance=='pipeline' signals
        with a resolved paper_id. Seed signals and paper-less pipeline signals
        used to duplicate on every rerun.
        """
        db_path = tmp_path / "t.db"
        cases = [_case()]
        signals = [
            {
                "caseId": "case-1",
                "headline": "Seed signal, no sources",
                "provenance": "seed",
                "sources": [],
            },
            {
                "caseId": "case-1",
                "headline": "Pipeline signal, unresolvable paper",
                "provenance": "pipeline",
                "sources": [{"arxiv_id": "arxiv:unknown.0001", "title": "Unresolvable"}],
            },
        ]
        _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals)

        stats1 = migrate_mod.run(db_path=str(db_path))
        import sqlite3
        conn = sqlite3.connect(str(db_path))
        n_after_1 = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        conn.close()

        stats2 = migrate_mod.run(db_path=str(db_path))
        conn = sqlite3.connect(str(db_path))
        n_after_2 = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        conn.close()

        assert stats1["signals"] == 2
        assert stats2["signals"] == 2
        assert n_after_1 == 2
        assert n_after_2 == 2  # not 4 — reruns must not duplicate

    def test_seed_signal_with_resolvable_paper_also_dedups(self, tmp_path, monkeypatch):
        db_path = tmp_path / "t.db"
        cases = [_case()]
        signals = [
            {
                "caseId": "case-1",
                "headline": "Signal backed by a resolvable paper",
                "provenance": "seed",
                "sources": [{"arxiv_id": "arxiv:2222.0001", "title": "Some Paper", "url": "https://x"}],
            },
        ]
        _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals)

        migrate_mod.run(db_path=str(db_path))
        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        n = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        conn.close()
        assert n == 1

    def test_signal_paper_resolves_across_reruns_merges_not_duplicates(self, tmp_path, monkeypatch):
        """Regression test: a signal migrated once with no resolvable source
        (paper_id stays NULL) must be updated in place -- not duplicated --
        once a later rerun's signals.json enriches the same signal (same
        caseId/headline) with a resolvable source, e.g. after correlate.py
        finds and attaches a matching paper.
        """
        db_path = tmp_path / "t.db"
        cases = [_case()]

        # First run: signal has no sources yet -- paper_id stays NULL.
        signals_v1 = [
            {
                "caseId": "case-1",
                "headline": "Signal whose paper appears later",
                "provenance": "pipeline",
                "sources": [],
            },
        ]
        data_dir = _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals_v1)
        migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        row = conn.execute(
            "SELECT paper_id FROM signals WHERE headline=?",
            ("Signal whose paper appears later",),
        ).fetchone()
        conn.close()
        assert row[0] is None

        # Second run: signals.json has been enriched (same caseId/headline)
        # with a now-resolvable source -- migrate.py's stub-insert loop
        # ingests that paper in the same run, so the exists-check resolves.
        signals_v2 = [
            {
                "caseId": "case-1",
                "headline": "Signal whose paper appears later",
                "provenance": "pipeline",
                "sources": [{"arxiv_id": "arxiv:3333.0001", "title": "Now Resolvable", "url": "https://x"}],
            },
        ]
        _write_json(data_dir / "signals.json", signals_v2)
        migrate_mod.run(db_path=str(db_path))

        conn = sqlite3.connect(str(db_path))
        try:
            rows = conn.execute(
                "SELECT paper_id FROM signals WHERE headline=?",
                ("Signal whose paper appears later",),
            ).fetchall()
        finally:
            conn.close()

        assert len(rows) == 1
        assert rows[0][0] == "arxiv:3333.0001"

    def test_orphaned_signal_case_id_is_skipped_not_crashed(self, tmp_path, monkeypatch):
        """Regression test: a signal whose caseId does not exist in cases.json
        (e.g. the two files drifted, or a case was later removed/renamed) used
        to raise sqlite3.IntegrityError inside the single conn_ctx() block,
        rolling back the ENTIRE migration -- including cases/signals from the
        same run that were perfectly valid. migrate.run() must instead skip
        just the orphaned signal (with a warning) and keep everything else.
        """
        db_path = tmp_path / "t.db"
        cases = [_case("case-1")]
        signals = [
            {
                "caseId": "case-1",
                "headline": "Valid signal for an existing case",
                "provenance": "seed",
                "sources": [],
            },
            {
                "caseId": "case-does-not-exist",
                "headline": "Orphaned signal, dangling caseId",
                "provenance": "pipeline",
                "sources": [],
            },
        ]
        _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals)

        # Must not raise sqlite3.IntegrityError / roll back the whole run.
        stats = migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        try:
            n_cases = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
            n_signals = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
            headlines = {r[0] for r in conn.execute("SELECT headline FROM signals").fetchall()}
        finally:
            conn.close()

        # The valid case and valid signal from the SAME run must survive --
        # not rolled back because of the one bad row.
        assert n_cases == 1
        assert n_signals == 1
        assert headlines == {"Valid signal for an existing case"}
        assert "Orphaned signal, dangling caseId" not in headlines

    def test_missing_or_none_case_id_is_skipped_not_inserted_as_null(self, tmp_path, monkeypatch):
        """Regression test: a signal with caseId=None or a missing caseId key
        used to bypass the exists-check entirely (only `if case_id:` ran) and
        fall through to upsert_signal(), inserting a 'ghost' row with
        case_id=NULL and no warning -- unlike the orphaned-caseId case, which
        is explicitly warned and skipped. Both must now be skipped the same way.
        """
        db_path = tmp_path / "t.db"
        cases = [_case("case-1")]
        signals = [
            {
                "caseId": "case-1",
                "headline": "Valid signal for an existing case",
                "provenance": "seed",
                "sources": [],
            },
            {
                "caseId": None,
                "headline": "Signal with explicit None caseId",
                "provenance": "pipeline",
                "sources": [],
            },
            {
                # No "caseId" key at all.
                "headline": "Signal missing the caseId key entirely",
                "provenance": "pipeline",
                "sources": [],
            },
        ]
        _setup_data_dir(tmp_path, monkeypatch, cases=cases, signals=signals)

        stats = migrate_mod.run(db_path=str(db_path))

        import sqlite3
        conn = sqlite3.connect(str(db_path))
        try:
            n_signals = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
            n_null_case_id = conn.execute(
                "SELECT COUNT(*) FROM signals WHERE case_id IS NULL"
            ).fetchone()[0]
            headlines = {r[0] for r in conn.execute("SELECT headline FROM signals").fetchall()}
        finally:
            conn.close()

        assert n_signals == 1
        assert n_null_case_id == 0
        assert headlines == {"Valid signal for an existing case"}
