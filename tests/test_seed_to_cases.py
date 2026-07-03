"""Tests for scripts/seed_to_cases.py.

Round-2 fixes:
  1. make_id() used to be a bare `slug[:40]` truncation with no collision
     handling; two different seed names truncating to the same 40-char slug
     were silently treated as "already exists" and the second was dropped.
     make_id()/entry_to_case() now route through the shared, collision-safe
     scripts/_id_utils.unique_id().
  2. main()'s live write path (`json.dump(all_cases, ...)`) used to have no
     backup step, unlike every sibling script that mutates cases.json
     (gen_programmatic.py, gen_prog*.py, merge_everyday_unlocks.py). It now
     writes a timestamped data/cases.backup.<stamp>.json before writing.

These tests run against a scratch DATA directory so the real repo
data/cases.json is never touched.
"""
from __future__ import annotations

import glob
import importlib
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))


@pytest.fixture()
def stc(monkeypatch):
    """Import scripts.seed_to_cases fresh and point its module-level DATA at
    a scratch dir so nothing here can touch the real data/cases.json."""
    for name in ("seed_to_cases", "_id_utils"):
        sys.modules.pop(name, None)
    mod = importlib.import_module("seed_to_cases")
    return mod


LONG1 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta First Variant"
LONG2 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Second Variant"


def _entry(name, why="why stalled text"):
    return {
        "name": name, "era": "2020s", "field": "Energy",
        "blocker_class": "energy.density", "why_stalled": why,
    }


def test_make_id_disambiguates_colliding_long_names(stc):
    used: set[str] = set()
    id1 = stc.make_id(LONG1, used)
    used.add(id1)
    id2 = stc.make_id(LONG2, used)
    assert id1 != id2, "two distinct >40-char-colliding names must not get the same id"


def test_make_id_without_existing_ids_still_works(stc):
    # Back-compat: calling with no `existing_ids` (no callers do this
    # in-repo, but the signature stays optional) returns the base slug.
    assert stc.make_id("Fresh Name Here") == "fresh-name-here"


def test_entry_to_case_never_drops_a_distinct_title_on_id_collision(stc, tmp_path, monkeypatch):
    """The core regression: two DIFFERENT titles whose first-40-char slugs
    are identical must both survive as separate cases, not have the second
    silently discarded as 'already exists'."""
    monkeypatch.setattr(stc, "DATA", tmp_path)
    (tmp_path / "cases.json").write_text("[]")

    existing = []
    existing_ids = {c["id"] for c in existing}
    existing_names = {c["title"].lower() for c in existing}

    case1 = stc.entry_to_case(_entry(LONG1), existing_ids)
    assert case1 is not None
    existing_ids.add(case1["id"])
    existing_names.add(LONG1.lower())

    case2 = stc.entry_to_case(_entry(LONG2), existing_ids)
    assert case2 is not None, "second distinct title must not be dropped due to id collision"
    assert case1["id"] != case2["id"]


def test_main_writes_backup_before_overwriting_cases_json(stc, tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(stc, "DATA", data_dir)

    original_cases = [{
        "id": "existing-case", "title": "Existing Case", "era": "2010s",
        "status": "stalled", "score": 50, "from": "Energy", "unlocks": ["Transport"],
        "blurb": "b", "then": "t", "blocker": "bl", "blockerType": "Energy density",
        "unlock": "", "now": "", "impact": [["a", "b"]], "diff": [["a", "b", "c"]],
    }]
    (data_dir / "cases.json").write_text(json.dumps(original_cases))

    seed_dir = tmp_path / "seeds"
    seed_dir.mkdir()
    (seed_dir / "seed_test.json").write_text(json.dumps([_entry("Brand New Unique Title")]))

    monkeypatch.setattr(
        sys, "argv",
        ["seed_to_cases", "--seed-dir", str(seed_dir)],
    )

    assert not list(data_dir.glob("cases.backup.*.json")), "sanity: no backups before running"
    stc.main()

    backups = list(data_dir.glob("cases.backup.*.json"))
    assert backups, "main() must write a data/cases.backup.<stamp>.json before overwriting cases.json"
    backed_up = json.loads(backups[0].read_text())
    assert backed_up == original_cases, "backup must be a snapshot of cases.json as it was BEFORE the write"

    new_cases = json.loads((data_dir / "cases.json").read_text())
    assert len(new_cases) == 2
    assert any(c["title"] == "Brand New Unique Title" for c in new_cases)


def test_main_skips_seed_entry_with_whitespace_variant_of_existing_title(stc, tmp_path, monkeypatch, capsys):
    """Round-4 fix: main()'s dedup check used to compare the RAW (unstripped)
    entry name against the set of already-stripped existing titles, so a seed
    name with stray leading/trailing whitespace never matched and was
    re-added as a duplicate on every rerun. name must be stripped before both
    the membership check and the existing_names.add() call."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(stc, "DATA", data_dir)

    original_cases = [{
        "id": "widget-foo", "title": "Widget Foo", "era": "2010s",
        "status": "stalled", "score": 50, "from": "Energy", "unlocks": ["Transport"],
        "blurb": "b", "then": "t", "blocker": "bl", "blockerType": "Energy density",
        "unlock": "", "now": "", "impact": [["a", "b"]], "diff": [["a", "b", "c"]],
    }]
    (data_dir / "cases.json").write_text(json.dumps(original_cases))

    seed_dir = tmp_path / "seeds"
    seed_dir.mkdir()
    # Whitespace-variant of the already-merged "Widget Foo" title.
    (seed_dir / "seed_test.json").write_text(json.dumps([_entry("  Widget Foo  ")]))

    monkeypatch.setattr(
        sys, "argv",
        ["seed_to_cases", "--dry-run", "--seed-dir", str(seed_dir)],
    )
    stc.main()

    # No new case should have been queued -- it must be recognized as a
    # duplicate of the existing (stripped) "Widget Foo" title.
    out = capsys.readouterr().out
    assert "Skipped (already exist): 1" in out
    assert "New cases to add: 0" in out


def test_main_skips_seed_entry_matching_existing_title_with_whitespace(stc, tmp_path, monkeypatch, capsys):
    """Round-5 fix: main()'s existing_names set used to be built from RAW
    (unstripped) existing case titles (`c['title'].lower()` with no
    `.strip()`), while the incoming seed entry's name IS stripped. So an
    existing case whose title carried incidental leading/trailing whitespace
    would never match a clean seed entry with the same title, and
    seed_to_cases.py would silently re-add it as a duplicate. existing_names
    must be built from stripped titles so the comparison is symmetric."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(stc, "DATA", data_dir)

    # Existing case's title carries stray whitespace (e.g. from an
    # LLM-authored seed or hand-edit).
    original_cases = [{
        "id": "widget-foo", "title": "  Widget Foo  ", "era": "2010s",
        "status": "stalled", "score": 50, "from": "Energy", "unlocks": ["Transport"],
        "blurb": "b", "then": "t", "blocker": "bl", "blockerType": "Energy density",
        "unlock": "", "now": "", "impact": [["a", "b"]], "diff": [["a", "b", "c"]],
    }]
    (data_dir / "cases.json").write_text(json.dumps(original_cases))

    seed_dir = tmp_path / "seeds"
    seed_dir.mkdir()
    # Clean version of the same title, as would come from a fresh seed entry.
    (seed_dir / "seed_test.json").write_text(json.dumps([_entry("Widget Foo")]))

    monkeypatch.setattr(
        sys, "argv",
        ["seed_to_cases", "--dry-run", "--seed-dir", str(seed_dir)],
    )
    stc.main()

    # Must be recognized as a duplicate of the existing (whitespace-padded)
    # "Widget Foo" title, not re-added.
    out = capsys.readouterr().out
    assert "Skipped (already exist): 1" in out
    assert "New cases to add: 0" in out


def test_main_dry_run_does_not_write_or_backup(stc, tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(stc, "DATA", data_dir)
    (data_dir / "cases.json").write_text("[]")

    seed_dir = tmp_path / "seeds"
    seed_dir.mkdir()
    (seed_dir / "seed_test.json").write_text(json.dumps([_entry("Some Title")]))

    monkeypatch.setattr(
        sys, "argv",
        ["seed_to_cases", "--dry-run", "--seed-dir", str(seed_dir)],
    )
    stc.main()

    assert not list(data_dir.glob("cases.backup.*.json"))
    assert json.loads((data_dir / "cases.json").read_text()) == []
