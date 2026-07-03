"""Regression tests for round-7 hardening of scripts/validate_data.py:

  - `cap = pair.get("cap") or {}` must not crash on an explicit `"cap": null`
    row in data/eval_pairs.json (previously `pair.get("cap", {})` only
    defaulted on a missing key, so an explicit null slipped through and the
    next `.get()` call raised AttributeError).
  - data/signals.json's `sources` loop must not crash on a non-dict entry;
    it should report a FAIL instead.
  - data/cases.json: `score` numeric range check (0-100), mirroring
    site/index.html's `Math.max(0, Math.min(100, _rawScore))` clamp.
  - data/signals.json: `scores.judge` / `scores.extraction_confidence`
    numeric range check (0-1), mirroring correlate.py's `_clamp01()`.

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
        },
    }
    (tmp_path / "taxonomy.json").write_text(json.dumps(tax), encoding="utf-8")

    cases = [
        {
            "id": "osmo",
            "title": "Osmotic Power",
            "status": "stalled",
            "score": 50,
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
        },
        {
            "id": "bad-score-high",
            "title": "Bad Score High",
            "status": "stalled",
            "score": 150,  # out of [0,100]
            "blockerType": "Membrane / interface efficiency",
            "unlocks": ["Materials & Chem"],
            "field": "Materials & Chem",
        },
        {
            "id": "bad-score-nonnumeric",
            "title": "Bad Score Non-numeric",
            "status": "stalled",
            "score": "high",  # not numeric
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
            "headline": "Good signal",
            "scores": {"judge": 0.8, "extraction_confidence": 0.7},
            "sources": [{"url": "https://example.com/a"}],
        },
        {
            "caseId": "osmo",
            "provenance": "pipeline",
            "headline": "Out-of-range judge/extraction_confidence",
            "scores": {"judge": 1.5, "extraction_confidence": -0.2},
            "sources": ["not-a-dict-source"],
        },
    ]
    (data_dir / "signals.json").write_text(json.dumps(signals), encoding="utf-8")

    # Explicit "cap": null -- a plausible LLM-produced value for an optional
    # object field, which must not crash the checker.
    eval_pairs = [
        {"case_id": "osmo", "cap": None},
        {"case_id": "osmo", "cap": {"blocker_classes": ["interface.efficiency"], "field": "Energy"}},
    ]
    (data_dir / "eval_pairs.json").write_text(json.dumps(eval_pairs), encoding="utf-8")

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


# --- eval_pairs.json: cap=None must not crash ------------------------------

def test_null_cap_does_not_crash(vd):
    # Previously `pair.get("cap", {})` let an explicit `"cap": null` through
    # as None, and the next `.get()` call raised AttributeError, crashing
    # the entire script instead of just not flagging that row.
    rc, out = _run_main(vd)
    assert isinstance(rc, int)
    assert "cap.blocker_classes not valid taxonomy ids: 0" in out
    assert "cap.field not a valid taxonomy field: 0" in out


# --- signals.json: non-dict source entry must not crash --------------------

def test_non_dict_source_entry_flagged_not_crashed(vd):
    rc, out = _run_main(vd)
    assert "source urls failing pattern check: 1" in out
    assert "not-a-dict-source" in out
    assert rc == 1


def test_dict_source_entry_with_good_url_not_flagged(vd):
    _, out = _run_main(vd)
    assert "https://example.com/a" not in out.split("source urls failing pattern check")[1] \
        if "source urls failing pattern check" in out else True


# --- cases.json: score range check -----------------------------------------

def test_bad_score_range_and_nonnumeric_flagged(vd):
    rc, out = _run_main(vd)
    assert "records with non-numeric/out-of-range score (0-100): 2" in out
    assert "'bad-score-high' score=150" in out
    assert "'bad-score-nonnumeric' score='high'" in out
    assert rc == 1


def test_good_score_not_flagged(vd):
    _, out = _run_main(vd)
    assert "'osmo' score=" not in out


# --- signals.json: scores.judge / scores.extraction_confidence range check -

def test_bad_signal_score_fields_flagged(vd):
    rc, out = _run_main(vd)
    assert (
        "scores.judge/scores.extraction_confidence non-numeric or outside "
        "clamped [0,1] range: 2"
    ) in out
    assert "scores.judge=1.5" in out
    assert "scores.extraction_confidence=-0.2" in out
    assert rc == 1


def test_good_signal_score_fields_not_flagged(vd):
    _, out = _run_main(vd)
    assert "scores.judge=0.8" not in out
    assert "scores.extraction_confidence=0.7" not in out
