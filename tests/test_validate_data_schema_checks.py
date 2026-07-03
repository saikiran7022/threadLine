"""Regression tests for the round-6 schema/range checks added to
scripts/validate_data.py:

  - data/cases.json: `confidence` numeric range, `diff`/`impact` row shape
  - data/processed_capabilities.json: `field`, `blocker_classes`,
    `maturity`, `confidence`
  - data/signals.json: `taxonomy.{intersection_ids,capability_classes,
    case_classes}` blocker-id validity and `delta` clamp range
  - data/seed_*.json: required keys, `field` validity, and the
    resolve_blocker() silent-fallback detector

These run against small synthetic fixtures (not the live data/ files) so
they stay meaningful regardless of the live data's current state, and so
they don't require mutating anything under data/.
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
        "fields": ["Materials & Chem", "Energy"],
        "blocker_classes": {
            "interface.efficiency": {"label": "Membrane / interface efficiency"},
            "manufacturing.precision": {"label": "Manufacturing precision & scale"},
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
            "confidence": 0.9,
            "diff": [["dimension", "before", "after"]],
            "impact": [["stat", "caption"]],
        },
        {
            "id": "bad-shapes",
            "title": "Bad Shapes",
            "status": "stalled",
            "score": 1,
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
            "confidence": 1.5,  # out of range
            "diff": [["only", "two"]],  # should be 3-element
            "impact": [["one", "two", "three"]],  # should be 2-element
        },
    ]
    (data_dir / "cases.json").write_text(json.dumps(cases), encoding="utf-8")

    signals = [
        {
            "caseId": "osmo",
            "provenance": "pipeline",
            "headline": "Good signal",
            "scores": {"judge": 0.9},
            "sources": [],
            "delta": 3,
            "taxonomy": {
                "intersection_ids": ["interface.efficiency"],
                "intersection_labels": [],
                "capability_classes": ["manufacturing.precision"],
                "case_classes": ["interface.efficiency"],
            },
        },
        {
            "caseId": "osmo",
            "provenance": "pipeline",
            "headline": "Bad taxonomy + delta signal",
            "scores": {"judge": 0.9},
            "sources": [],
            "delta": 9,  # out of clamped 1-5 range
            "taxonomy": {
                "intersection_ids": ["not.a.real.blocker"],
                "intersection_labels": [],
                "capability_classes": [],
                "case_classes": [],
            },
        },
    ]
    (data_dir / "signals.json").write_text(json.dumps(signals), encoding="utf-8")

    processed = [
        {
            "source_id": "2606.00001v1",
            "source_title": "Some Paper Title",
            "capability": "A real, distinct generated capability description",
            "field": "Energy",
            "blocker_classes": ["interface.efficiency"],
            "maturity": 3,
            "confidence": 0.6,
        },
        {
            "source_id": "2606.00002v1",
            "source_title": "Another Paper Title",
            "capability": "Another real generated capability description",
            "field": "Not A Real Field",
            "blocker_classes": ["interface.efficiency", "bogus.blocker"],
            "maturity": 7,  # out of range
            "confidence": -0.1,  # out of range
        },
    ]
    (data_dir / "processed_capabilities.json").write_text(
        json.dumps(processed), encoding="utf-8"
    )

    # Two seed files: one clean (dotted blocker_class), one with schema
    # violations (missing key, bad field, unresolvable blocker_reason).
    seed_clean = [
        {
            "name": "Good Seed Entry",
            "era": "2000-2010",
            "field": "Energy",
            "blocker_class": "interface.efficiency",
            "why_stalled": "because reasons",
        },
        {
            "name": "Good Seed Entry (label form)",
            "era": "2000-2010",
            "field": "Materials & Chem",
            "blocker_reason": "Manufacturing precision & scale",
            "why_stalled": "because reasons",
        },
    ]
    (data_dir / "seed_clean_topic.json").write_text(
        json.dumps(seed_clean), encoding="utf-8"
    )

    seed_bad = [
        {
            # missing "era" and blocker_class/blocker_reason
            "name": "Missing Fields Entry",
            "field": "Energy",
            "why_stalled": "because reasons",
        },
        {
            "name": "Bad Field Entry",
            "era": "2000-2010",
            "field": "Not A Real Field",
            "blocker_class": "interface.efficiency",
            "why_stalled": "because reasons",
        },
        {
            "name": "Unresolvable Blocker Entry",
            "era": "2000-2010",
            "field": "Energy",
            "blocker_reason": "Completely unrelated gibberish xyz123",
            "why_stalled": "because reasons",
        },
    ]
    (data_dir / "seed_bad_topic.json").write_text(
        json.dumps(seed_bad), encoding="utf-8"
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


# --- cases.json: confidence / diff / impact -------------------------------

def test_bad_confidence_flagged_as_hard_failure(vd):
    rc, out = _run_main(vd)
    assert "records with non-numeric/out-of-range confidence (0-1): 1" in out
    assert "'bad-shapes' confidence=1.5" in out
    assert rc == 1


def test_good_confidence_not_flagged(vd):
    _, out = _run_main(vd)
    assert "'osmo' confidence=" not in out


def test_bad_diff_row_shape_flagged(vd):
    rc, out = _run_main(vd)
    assert "diff rows not a 3-element [dimension, before, after] list: 1" in out
    assert "'bad-shapes' diff row=" in out
    assert rc == 1


def test_bad_impact_row_shape_flagged(vd):
    rc, out = _run_main(vd)
    assert "impact rows not a 2-element [stat, caption] list: 1" in out
    assert "'bad-shapes' impact row=" in out
    assert rc == 1


# --- signals.json: taxonomy sub-fields / delta ----------------------------

def test_bad_taxonomy_blocker_id_flagged(vd):
    rc, out = _run_main(vd)
    assert (
        "taxonomy sub-fields (intersection_ids/capability_classes/"
        "case_classes) with ids not in taxonomy.blocker_classes: 1"
    ) in out
    assert "intersection_ids contains invalid id 'not.a.real.blocker'" in out
    assert rc == 1


def test_valid_taxonomy_ids_not_flagged(vd):
    _, out = _run_main(vd)
    assert "interface.efficiency'" not in out.split("taxonomy sub-fields")[0]


def test_delta_out_of_range_flagged(vd):
    rc, out = _run_main(vd)
    assert "delta outside correlate.py's clamped 1-5 range: 1" in out
    assert "delta=9" in out
    assert rc == 1


def test_delta_in_range_not_flagged(vd):
    _, out = _run_main(vd)
    assert "delta=3" not in out


# --- processed_capabilities.json ------------------------------------------

def test_processed_bad_field_flagged(vd):
    rc, out = _run_main(vd)
    assert "field not a valid taxonomy field: 1" in out
    assert "source_id='2606.00002v1' field='Not A Real Field'" in out
    assert rc == 1


def test_processed_bad_blocker_class_flagged(vd):
    rc, out = _run_main(vd)
    assert "blocker_classes entries not valid taxonomy ids: 1" in out
    assert "blocker_class='bogus.blocker'" in out
    assert rc == 1


def test_processed_bad_maturity_flagged(vd):
    rc, out = _run_main(vd)
    assert "maturity not numeric in [1,5]: 1" in out
    assert "maturity=7" in out
    assert rc == 1


def test_processed_bad_confidence_flagged(vd):
    rc, out = _run_main(vd)
    assert "confidence not numeric in [0,1]: 1" in out
    assert "source_id='2606.00002v1' confidence=-0.1" in out
    assert rc == 1


def test_processed_clean_row_not_flagged(vd):
    _, out = _run_main(vd)
    assert "source_id='2606.00001v1' field=" not in out
    assert "source_id='2606.00001v1' confidence=" not in out


# --- seed_*.json -----------------------------------------------------------

def test_seed_missing_keys_flagged(vd):
    rc, out = _run_main(vd)
    assert "data/seed_*.json (2 files, 5 entries)" in out
    assert "entries missing required keys" in out
    assert "seed_bad_topic.json[0]" in out
    assert "'era'" in out
    assert "blocker_class/blocker_reason" in out
    assert rc == 1


def test_seed_bad_field_flagged(vd):
    rc, out = _run_main(vd)
    assert "entries with field not a valid taxonomy field: 1" in out
    assert "seed_bad_topic.json[1] field='Not A Real Field'" in out
    assert rc == 1


def test_seed_unresolvable_blocker_flagged(vd):
    rc, out = _run_main(vd)
    assert "silently fall back to manufacturing.precision" in out
    assert "seed_bad_topic.json[2]" in out
    assert "Completely unrelated gibberish xyz123" in out
    assert rc == 1


def test_seed_clean_entries_not_flagged(vd):
    _, out = _run_main(vd)
    assert "seed_clean_topic.json[0]" not in out
    assert "seed_clean_topic.json[1]" not in out
