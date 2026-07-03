"""Regression tests for scripts/validate_data.py's data-quality checks.

Covers the two checks central to this round's data-integrity findings:
  - "pipeline signals below correlate.py's default accept_threshold"
    (data/signals.json rows that could not have been produced by the
    current correlate.py gate: `if relevance < accept_threshold: continue`)
  - "capability text identical to source_title (heuristic/dry-run
    placeholder rows)" (data/processed_capabilities.json rows matching the
    `_heuristic_extract()` --dry-run fingerprint)

These run against small synthetic fixtures (not the live data/ files) so
they stay meaningful regardless of whether/when the flagged live rows are
ever cleaned up, and so they don't require mutating anything under data/.
"""
from __future__ import annotations

import importlib
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest


@pytest.fixture()
def vd(monkeypatch, tmp_path):
    """Import scripts.validate_data with DATA repointed at a temp fixture dir."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    tax = {
        "fields": ["Materials & Chem"],
        "blocker_classes": {
            "interface.efficiency": {"label": "Membrane / interface efficiency"},
        },
    }
    (tmp_path / "taxonomy.json").write_text(json.dumps(tax), encoding="utf-8")

    cases = [
        {
            "id": "osmo",
            "title": "Osmotic Power",
            "status": "stalled",
            "score": 1,
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
        },
        {
            "id": "foo-bar",
            "title": "Foo Bar",
            "status": "stalled",
            "score": 1,
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
        },
        {
            "id": "foo-bar-2",
            "title": "Foo Bar (second name string)",
            "status": "stalled",
            "score": 1,
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
        },
    ]
    (data_dir / "cases.json").write_text(json.dumps(cases), encoding="utf-8")

    signals = [
        {
            "caseId": "osmo",
            "provenance": "pipeline",
            "headline": "Below-threshold junk signal",
            "scores": {"judge": 0.05},
            "sources": [],
        },
        {
            "caseId": "osmo",
            "provenance": "pipeline",
            "headline": "Legit accepted signal",
            "scores": {"judge": 0.81},
            "sources": [],
        },
        {
            "caseId": "osmo",
            "provenance": "seed",
            "headline": "Seed signal has no judge score",
            "scores": {"judge": None},
            "sources": [],
        },
    ]
    (data_dir / "signals.json").write_text(json.dumps(signals), encoding="utf-8")

    processed = [
        {
            "source_id": "2606.00001v1",
            "source_title": "Some Paper Title",
            "capability": "Some Paper Title",  # heuristic/dry-run placeholder
        },
        {
            "source_id": "2606.00002v1",
            "source_title": "Another Paper Title",
            "capability": "A real, distinct generated capability description",
        },
    ]
    (data_dir / "processed_capabilities.json").write_text(
        json.dumps(processed), encoding="utf-8"
    )

    sys.modules.pop("scripts.validate_data", None)
    mod = importlib.import_module("scripts.validate_data")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "DATA", data_dir)
    yield mod
    sys.modules.pop("scripts.validate_data", None)


def _run_main(vd):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = vd.main()
    return rc, buf.getvalue()


def test_sub_threshold_pipeline_signal_flagged_as_warning_not_failure(vd):
    rc, out = _run_main(vd)
    assert "pipeline signals below correlate.py's default accept_threshold" in out
    assert "pipeline signals below correlate.py's default accept_threshold (0.4): 1" in out
    assert "judge=0.05" in out
    assert "Below-threshold junk signal"[:60] in out
    # Sub-threshold pipeline signals are a content-quality warning, not a
    # schema violation: they must not fail the run on their own.
    assert rc == 0


def test_accepted_pipeline_signal_and_seed_signal_not_flagged(vd):
    _, out = _run_main(vd)
    assert "Legit accepted signal" not in out
    assert "Seed signal has no judge score" not in out


def test_placeholder_capability_row_flagged(vd):
    rc, out = _run_main(vd)
    assert (
        "capability text identical to source_title "
        "(heuristic/dry-run placeholder rows): 1"
    ) in out
    assert "source_id='2606.00001v1'" in out
    assert rc == 0  # informational warning, not a hard failure


def test_real_capability_row_not_flagged(vd):
    _, out = _run_main(vd)
    assert "2606.00002v1" not in out


def test_id_suffix_collision_flagged_as_warning_not_failure(vd):
    # "foo-bar-2"'s base id "foo-bar" is also a case id -- the exact bug
    # class produced by scripts/_id_utils.py's unique_suffix() silently
    # coining a "-N" id instead of the generator's own name-based dedup
    # catching the collision (see round-4 desertec/desertec-2 and
    # thorium-molten-salt-reactor/-2 merges).
    rc, out = _run_main(vd)
    assert "id-suffix collisions (possible dupes, manual review): 1" in out
    assert "'foo-bar-2'" in out
    assert "'foo-bar'" in out
    # Informational: has a real false-positive rate (e.g. direct-air-capture-at
    # vs direct-air-capture-at-2 are genuinely distinct cases), so it must not
    # fail the run on its own.
    assert rc == 0


def test_case_with_no_suffix_collision_not_flagged(vd):
    _, out = _run_main(vd)
    assert "shares base id" not in out.replace("'foo-bar-2' shares base id 'foo-bar'", "")
