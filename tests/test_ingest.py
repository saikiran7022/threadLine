"""Tests for pipeline/ingest.py — no network, no LLM calls."""
from __future__ import annotations

import json
import os

import pytest

import pipeline.ingest as ingest_mod
from pipeline.sources.base import Source


# --------------------------------------------------------------------------- #
# _atomic_write_json — crash-safe writes (must never leave a truncated file)
# --------------------------------------------------------------------------- #

class TestAtomicWriteJson:
    def test_normal_write_produces_valid_json(self, tmp_path):
        target = tmp_path / "seen_ids.json"
        ingest_mod._atomic_write_json(target, ["a", "b", "c"])

        assert json.loads(target.read_text()) == ["a", "b", "c"]

    def test_overwrites_existing_file(self, tmp_path):
        target = tmp_path / "inbox.json"
        target.write_text(json.dumps([{"old": True}]))

        ingest_mod._atomic_write_json(target, [{"new": True}])

        assert json.loads(target.read_text()) == [{"new": True}]

    def test_crash_mid_write_leaves_previous_file_untouched(self, tmp_path, monkeypatch):
        """A crash (here: os.replace raising, simulating a kill -9 right
        before the atomic rename lands) must leave the previously-committed
        file byte-for-byte intact, not a truncated/corrupt one — so the next
        run's json.loads(path.read_text()) doesn't raise JSONDecodeError."""
        target = tmp_path / "seen_ids.json"
        original = json.dumps(["existing-1", "existing-2"])
        target.write_text(original)

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(ingest_mod.os, "replace", boom)

        with pytest.raises(OSError):
            ingest_mod._atomic_write_json(target, ["new-1", "new-2", "new-3"])

        # The on-disk file is exactly what it was before the failed write.
        assert target.read_text() == original
        # And it's still valid, parseable JSON — no truncation occurred.
        assert json.loads(target.read_text()) == ["existing-1", "existing-2"]

    def test_crash_mid_write_cleans_up_temp_file(self, tmp_path, monkeypatch):
        target = tmp_path / "inbox.json"
        target.write_text("[]")

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(ingest_mod.os, "replace", boom)

        with pytest.raises(OSError):
            ingest_mod._atomic_write_json(target, [{"x": 1}])

        # No leftover .tmp files in the directory.
        leftovers = [p for p in tmp_path.iterdir() if p.name != target.name]
        assert leftovers == []


# --------------------------------------------------------------------------- #
# _migrate_bare_ids
# --------------------------------------------------------------------------- #

class TestMigrateBareIds:
    def test_bare_arxiv_id_gets_prefixed(self, tmp_path, monkeypatch):
        ledger_f = tmp_path / "seen_ids.json"
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)

        seen = {"2301.12345"}
        ingest_mod._migrate_bare_ids(seen)

        assert seen == {"arxiv:2301.12345"}
        assert json.loads(ledger_f.read_text()) == ["arxiv:2301.12345"]

    def test_bare_arxiv_id_with_version_suffix_stripped(self, tmp_path, monkeypatch):
        ledger_f = tmp_path / "seen_ids.json"
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)

        seen = {"2301.12345v2"}
        ingest_mod._migrate_bare_ids(seen)

        assert seen == {"arxiv:2301.12345"}

    def test_already_prefixed_ids_left_unchanged(self, tmp_path, monkeypatch):
        ledger_f = tmp_path / "seen_ids.json"
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)

        seen = {"arxiv:2301.12345", "rss:abcdef123456"}
        original = set(seen)
        ingest_mod._migrate_bare_ids(seen)

        assert seen == original
        # No write should happen when nothing needed migrating.
        assert not ledger_f.exists()

    def test_idempotent_on_rerun(self, tmp_path, monkeypatch):
        ledger_f = tmp_path / "seen_ids.json"
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)

        seen = {"2301.12345"}
        ingest_mod._migrate_bare_ids(seen)
        first = set(seen)
        ingest_mod._migrate_bare_ids(seen)  # should be a no-op the second time

        assert seen == first == {"arxiv:2301.12345"}

    def test_non_numeric_bare_id_left_unchanged(self, tmp_path, monkeypatch):
        """An id with no ':' that doesn't look like an arxiv id (doesn't
        start with a digit) should be passed through untouched."""
        ledger_f = tmp_path / "seen_ids.json"
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)

        seen = {"some-weird-id"}
        ingest_mod._migrate_bare_ids(seen)

        assert seen == {"some-weird-id"}
        assert not ledger_f.exists()


# --------------------------------------------------------------------------- #
# _discover_sources — auto-registration
# --------------------------------------------------------------------------- #

class TestDiscoverSources:
    def test_all_known_source_plugins_registered(self):
        sources = ingest_mod._discover_sources()
        for expected in ("arxiv", "semantic_scholar", "github_archived", "rss"):
            assert expected in sources, f"{expected} should be auto-discovered"
            assert issubclass(sources[expected], Source)

    def test_base_source_itself_not_registered(self):
        sources = ingest_mod._discover_sources()
        assert Source not in sources.values()


# --------------------------------------------------------------------------- #
# run() — cross-source dedupe / cutoff-date filtering
# --------------------------------------------------------------------------- #

def _make_fake_source_class(items):
    """Build a fresh Source subclass that returns a fixed item list — run()
    instantiates it itself (`source_cls()`), so the items must be captured
    in a closure rather than passed to __init__."""
    class _FakeSource(Source):
        name = "fake"
        label = "Fake Source"

        def fetch(self, config):
            return items
    return _FakeSource


def _make_recording_source_class(received: list):
    """A fake source whose fetch() records the config dict it was given,
    so tests can assert on what run() actually delivers."""
    class _RecordingSource(Source):
        name = "fake"
        label = "Recording Fake Source"

        def fetch(self, config):
            received.append(config)
            return []
    return _RecordingSource


class TestRunDedupeAndCutoff:
    def _setup(self, tmp_path, monkeypatch, items, seen=None, inbox=None):
        data = tmp_path / "data"
        data.mkdir()
        ledger_f = data / "seen_ids.json"
        inbox_f = data / "inbox.json"
        ledger_f.write_text(json.dumps(sorted(seen or [])))
        inbox_f.write_text(json.dumps(inbox or []))

        monkeypatch.setattr(ingest_mod, "DATA", data)
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)
        monkeypatch.setattr(ingest_mod, "INBOX", inbox_f)

        fake_cls = _make_fake_source_class(items)
        monkeypatch.setattr(ingest_mod, "_discover_sources", lambda: {"fake": fake_cls})

        # Never touch the real repo's SQLite DB from tests.
        monkeypatch.setattr("pipeline.db.init_db",
                             lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no db in tests")))

        config_f = tmp_path / "sources_config.json"
        config_f.write_text(json.dumps({"sources": {"fake": {"enabled": True}}}))
        return ledger_f, inbox_f, str(config_f)

    def test_already_seen_item_is_skipped(self, tmp_path, monkeypatch):
        items = [{
            "id": "dup1", "source": "fake", "title": "Dup", "abstract": "",
            "published": "2099-01-01T00:00:00Z", "url": "https://example.invalid/dup1",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(
            tmp_path, monkeypatch, items, seen={"fake:dup1"})

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert fresh == []
        assert json.loads(inbox_f.read_text()) == []

    def test_stale_item_filtered_by_cutoff(self, tmp_path, monkeypatch):
        items = [{
            "id": "old1", "source": "fake", "title": "Old", "abstract": "",
            "published": "2000-01-01T00:00:00Z", "url": "https://example.invalid/old1",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert fresh == []
        assert json.loads(inbox_f.read_text()) == []

    def test_unparsable_published_date_is_kept(self, tmp_path, monkeypatch):
        items = [{
            "id": "weird1", "source": "fake", "title": "Weird date", "abstract": "",
            "published": "not-a-real-date", "url": "https://example.invalid/weird1",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert len(fresh) == 1
        assert fresh[0]["id"] == "fake:weird1"

    def test_fresh_item_added_and_seen_updated(self, tmp_path, monkeypatch):
        items = [{
            "id": "new1", "source": "fake", "title": "Brand New", "abstract": "",
            "published": "2099-01-01T00:00:00Z", "url": "https://example.invalid/new1",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert len(fresh) == 1
        assert fresh[0]["id"] == "fake:new1"
        seen = json.loads(ledger_f.read_text())
        assert "fake:new1" in seen
        inbox = json.loads(inbox_f.read_text())
        assert len(inbox) == 1
        assert inbox[0]["id"] == "fake:new1"

    def test_bare_date_published_recent_is_kept_not_crashed(self, tmp_path, monkeypatch):
        """A date-only 'published' value (no time/timezone component, e.g.
        Semantic Scholar's publicationDate: 'YYYY-MM-DD') parses to a naive
        datetime. Comparing it against the tz-aware cutoff must not raise
        TypeError, and a recent bare date should be kept as fresh."""
        recent = "2026-07-01"  # within the 7-day cutoff of "today" (2026-07-03)
        items = [{
            "id": "bare1", "source": "fake", "title": "Bare date recent", "abstract": "",
            "published": recent, "url": "https://example.invalid/bare1",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert len(fresh) == 1
        assert fresh[0]["id"] == "fake:bare1"

    def test_bare_date_published_stale_is_filtered_not_crashed(self, tmp_path, monkeypatch):
        """A stale bare-date 'published' value should be correctly filtered
        by the cutoff (not crash, and not just defensively kept)."""
        items = [{
            "id": "bare2", "source": "fake", "title": "Bare date stale", "abstract": "",
            "published": "2000-01-01", "url": "https://example.invalid/bare2",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert fresh == []
        assert json.loads(inbox_f.read_text()) == []

    def test_semantic_scholar_shaped_bare_date_does_not_crash(self, tmp_path, monkeypatch):
        """Reproduces the exact shape semantic_scholar_source.py produces:
        'published': paper.get('publicationDate') or str(paper.get('year', ''))
        -- a bare YYYY-MM-DD string with no time/timezone component."""
        items = [{
            "id": "ss1", "source": "semantic_scholar", "title": "SS paper",
            "abstract": "abs", "published": "2023-05-12",
            "url": "https://example.invalid/ss1", "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        # Must not raise TypeError comparing naive vs aware datetimes.
        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        # Stale (2023) relative to "today", so correctly filtered rather than crashing.
        assert fresh == []

    def test_item_missing_id_is_skipped_not_batch_crashing(self, tmp_path, monkeypatch):
        """One item missing 'id' in a batch must not raise KeyError and
        discard every other successfully-fetched item in the same run() —
        it should be skipped (with a WARN) while well-formed items still
        make it into `fresh`, inbox.json, and seen_ids.json."""
        good = {
            "id": "good1", "source": "fake", "title": "Good item", "abstract": "",
            "published": "2099-01-01T00:00:00Z", "url": "https://example.invalid/good1",
            "category": "x",
        }
        no_id = {
            "source": "fake", "title": "No id item", "abstract": "",
            "published": "2099-01-01T00:00:00Z", "url": "https://example.invalid/noid",
            "category": "x",
        }
        items = [good, no_id]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert len(fresh) == 1
        assert fresh[0]["id"] == "fake:good1"

        seen = json.loads(ledger_f.read_text())
        assert "fake:good1" in seen

        inbox = json.loads(inbox_f.read_text())
        assert len(inbox) == 1
        assert inbox[0]["id"] == "fake:good1"

    def test_item_with_empty_string_id_is_skipped(self, tmp_path, monkeypatch):
        """An empty-string 'id' is falsy and should be treated the same as
        a missing 'id' — skipped, not turned into a bogus 'fake:' entry."""
        items = [{
            "id": "", "source": "fake", "title": "Empty id item", "abstract": "",
            "published": "2099-01-01T00:00:00Z", "url": "https://example.invalid/emptyid",
            "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert fresh == []
        assert json.loads(inbox_f.read_text()) == []

    def test_missing_published_key_is_kept(self, tmp_path, monkeypatch):
        """KeyError from a missing 'published' field must be tolerated the
        same way as an unparsable date string."""
        items = [{
            "id": "nopub1", "source": "fake", "title": "No pub date", "abstract": "",
            "url": "https://example.invalid/nopub1", "category": "x",
        }]
        ledger_f, inbox_f, config_path = self._setup(tmp_path, monkeypatch, items)

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=False, config_path=config_path)

        assert len(fresh) == 1
        assert fresh[0]["id"] == "fake:nopub1"


# --------------------------------------------------------------------------- #
# demo_reset — fixture-id trim must match ingest.py's 'source:fix.NNNN' scheme
# --------------------------------------------------------------------------- #

class TestDemoResetFixtureTrim:
    def _setup(self, tmp_path, monkeypatch, seen):
        import pipeline.demo_reset as demo_reset_mod

        data = tmp_path / "data"
        data.mkdir()
        (data / "seen_ids.json").write_text(json.dumps(sorted(seen)))
        (data / "inbox.json").write_text(json.dumps([{"stale": "leftover"}]))
        (data / "extracted_capabilities.json").write_text(json.dumps([{"stale": "leftover"}]))

        monkeypatch.setattr(demo_reset_mod, "DATA", data)
        return demo_reset_mod, data

    def test_prefixed_fixture_ids_are_trimmed(self, tmp_path, monkeypatch):
        """Fixture ids in the current 'source:fix.NNNN' format (as written
        by ingest.py's run()) must be fully cleared, not left behind as a
        no-op."""
        seen = {"arxiv:fix.0001", "arxiv:fix.0002", "arxiv:fix.0003"}
        demo_reset_mod, data = self._setup(tmp_path, monkeypatch, seen)

        demo_reset_mod.run()

        remaining = json.loads((data / "seen_ids.json").read_text())
        assert remaining == []
        assert json.loads((data / "inbox.json").read_text()) == []
        assert json.loads((data / "extracted_capabilities.json").read_text()) == []

    def test_non_fixture_ids_are_preserved(self, tmp_path, monkeypatch):
        seen = {"arxiv:fix.0001", "arxiv:2301.12345", "rss:abcdef123456"}
        demo_reset_mod, data = self._setup(tmp_path, monkeypatch, seen)

        demo_reset_mod.run()

        remaining = json.loads((data / "seen_ids.json").read_text())
        assert remaining == ["arxiv:2301.12345", "rss:abcdef123456"]

    def test_bare_legacy_fixture_ids_still_trimmed(self, tmp_path, monkeypatch):
        """Backwards-compat: pre-refactor bare fixture ids ('fix.0001', no
        source prefix) must still be trimmed correctly."""
        seen = {"fix.0001", "fix.0002", "arxiv:2301.12345"}
        demo_reset_mod, data = self._setup(tmp_path, monkeypatch, seen)

        demo_reset_mod.run()

        remaining = json.loads((data / "seen_ids.json").read_text())
        assert remaining == ["arxiv:2301.12345"]

    def test_second_ingest_run_after_reset_re_adds_fixture_items(self, tmp_path, monkeypatch):
        """End-to-end: after demo_reset trims prefixed fixture ids, a second
        dry-run ingest.run() must treat the fixture items as fresh again
        (not silently produce an empty inbox forever)."""
        data = tmp_path / "data"
        data.mkdir()

        # Simulate state after a first `make demo` run: fixture ids already
        # recorded in seen_ids.json under the prefixed scheme.
        fixture_ids = {f"arxiv:{it['id']}" for it in json.loads(ingest_mod.FIXTURES.read_text())}
        (data / "seen_ids.json").write_text(json.dumps(sorted(fixture_ids)))
        (data / "inbox.json").write_text("[]")
        (data / "extracted_capabilities.json").write_text("[]")

        import pipeline.demo_reset as demo_reset_mod
        monkeypatch.setattr(demo_reset_mod, "DATA", data)
        monkeypatch.setattr(ingest_mod, "DATA", data)
        monkeypatch.setattr(ingest_mod, "LEDGER", data / "seen_ids.json")
        monkeypatch.setattr(ingest_mod, "INBOX", data / "inbox.json")

        # Never touch the real repo's SQLite DB from tests.
        monkeypatch.setattr("pipeline.db.init_db",
                             lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no db in tests")))

        demo_reset_mod.run()

        fresh = ingest_mod.run(days=7, max_per_cat=25, dry_run=True)

        assert len(fresh) == len(fixture_ids)
        inbox = json.loads((data / "inbox.json").read_text())
        assert len(inbox) == len(fixture_ids)


# --------------------------------------------------------------------------- #
# run() (live path) — CLI --max/--days must actually reach source.fetch()
# --------------------------------------------------------------------------- #

class TestCliLimitsReachSourceFetch:
    def _setup(self, tmp_path, monkeypatch, source_cfg_extra=None):
        data = tmp_path / "data"
        data.mkdir()
        ledger_f = data / "seen_ids.json"
        inbox_f = data / "inbox.json"
        ledger_f.write_text("[]")
        inbox_f.write_text("[]")

        monkeypatch.setattr(ingest_mod, "DATA", data)
        monkeypatch.setattr(ingest_mod, "LEDGER", ledger_f)
        monkeypatch.setattr(ingest_mod, "INBOX", inbox_f)

        received: list = []
        fake_cls = _make_recording_source_class(received)
        monkeypatch.setattr(ingest_mod, "_discover_sources", lambda: {"fake": fake_cls})

        monkeypatch.setattr("pipeline.db.init_db",
                             lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no db in tests")))

        cfg = {"enabled": True}
        if source_cfg_extra:
            cfg.update(source_cfg_extra)
        config_f = tmp_path / "sources_config.json"
        config_f.write_text(json.dumps({"sources": {"fake": cfg}}))
        return received, str(config_f)

    def test_cli_max_and_days_reach_fetch_when_config_omits_them(self, tmp_path, monkeypatch):
        """The documented `--max`/`--days` CLI flags must actually be
        delivered to a source's fetch() config when the source's own JSON
        config doesn't specify max_per_cat/days explicitly."""
        received, config_path = self._setup(tmp_path, monkeypatch)

        ingest_mod.run(days=3, max_per_cat=99, dry_run=False, config_path=config_path)

        assert len(received) == 1
        assert received[0]["max_per_cat"] == 99
        assert received[0]["days"] == 3
        assert received[0]["enabled"] is True

    def test_explicit_source_config_overrides_cli_defaults(self, tmp_path, monkeypatch):
        """An explicit max_per_cat/days key in the source's own JSON config
        must win over the CLI-level --max/--days defaults."""
        received, config_path = self._setup(
            tmp_path, monkeypatch, source_cfg_extra={"max_per_cat": 7, "days": 14})

        ingest_mod.run(days=3, max_per_cat=99, dry_run=False, config_path=config_path)

        assert len(received) == 1
        assert received[0]["max_per_cat"] == 7
        assert received[0]["days"] == 14
