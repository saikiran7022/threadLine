"""Tests for Phase 4 (top-N per case + dedupe + judge-only score calibration)
in pipeline/correlate.py.

All LLM judge calls and embedding calls are monkeypatched — no network.
"""
from __future__ import annotations

import json

import pipeline.correlate as correlate


TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density"},
    }
}

CASE = {
    "id": "ev",
    "title": "The Electric Car",
    "then": "Electric cars were sold early 1900s and again in 1996.",
    "blocker": "Battery energy density and cost were too poor for range parity.",
    "now": "EVs are ~1 in 5 new cars sold globally.",
    "from": "Transport",
    "blockerType": "Energy density",
    "score": 50,
}


def _cap(capability: str, maturity: int = 2, confidence: float = 0.5, idx: int = 0) -> dict:
    return {
        "field": "Materials & Chem",
        "capability": capability,
        "blocker_classes": ["energy.density"],
        "maturity": maturity,
        "confidence": confidence,
        "source_title": f"Paper {idx}",
        "source_url": f"https://example.org/cap{idx}",
    }


def _setup(tmp_path, monkeypatch, caps, cases):
    data = tmp_path / "data"
    data.mkdir()
    (tmp_path / "taxonomy.json").write_text(json.dumps(TAX))
    cases_f = data / "cases.json"
    caps_f = data / "extracted_capabilities.json"
    signals_f = data / "signals.json"
    processed_f = data / "processed_capabilities.json"
    cases_f.write_text(json.dumps(cases))
    caps_f.write_text(json.dumps(caps))
    signals_f.write_text(json.dumps([]))
    processed_f.write_text(json.dumps([]))

    monkeypatch.setattr(correlate, "ROOT", tmp_path)
    monkeypatch.setattr(correlate, "DATA", data)
    monkeypatch.setattr(correlate, "CASES", cases_f)
    monkeypatch.setattr(correlate, "CAPS_IN", caps_f)
    monkeypatch.setattr(correlate, "SIGNALS", signals_f)
    monkeypatch.setattr(correlate, "PROCESSED", processed_f)

    return cases_f, caps_f, signals_f, processed_f


def test_topn_default_caps_at_three_highest_scoring(tmp_path, monkeypatch):
    """6 distinct candidates, varying confidence (non-judge relevance) ->
    at most 3 signals, and they are the 3 highest-scoring."""
    caps = [
        _cap("Solid-state battery cell with high energy density", confidence=0.9, idx=0),
        _cap("Improved thermal coating for turbine blades", confidence=0.5, idx=1),
        _cap("Novel catalyst for green ammonia synthesis", confidence=0.8, idx=2),
        _cap("Lightweight composite for aircraft fuselage panels", confidence=0.55, idx=3),
        _cap("Room-temperature superconducting wire prototype", confidence=0.95, idx=4),
        _cap("Self-healing polymer coating for pipelines", confidence=0.6, idx=5),
    ]
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=caps, cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) <= 3
    assert len(signals) == 3

    # Highest confidence values were 0.95, 0.9, 0.8 -> superconductor,
    # solid-state battery, ammonia catalyst.
    headlines = {s["headline"] for s in signals}
    assert "Room-temperature superconducting wire prototype (cross-field: Materials & Chem)" in headlines
    assert "Solid-state battery cell with high energy density (cross-field: Materials & Chem)" in headlines
    assert "Novel catalyst for green ammonia synthesis (cross-field: Materials & Chem)" in headlines
    assert "Improved thermal coating for turbine blades (cross-field: Materials & Chem)" not in headlines
    assert "Lightweight composite for aircraft fuselage panels (cross-field: Materials & Chem)" not in headlines
    assert "Self-healing polymer coating for pipelines (cross-field: Materials & Chem)" not in headlines


def test_near_identical_capability_is_deduped(tmp_path, monkeypatch):
    """Two near-identical capability headlines + one distinct -> the
    near-dup (lower-scoring) is dropped, the distinct one is kept."""
    caps = [
        _cap("Solid-state battery with high energy density cathode", confidence=0.9, idx=0),
        _cap("Solid state battery with high energy density cathode!", confidence=0.85, idx=1),
        _cap("Completely unrelated thermal interface coating", confidence=0.7, idx=2),
    ]
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=caps, cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    headlines = [s["headline"] for s in signals]

    # Near-dup pair: only the higher-scoring one (idx 0, confidence 0.9) kept.
    assert "Solid-state battery with high energy density cathode (cross-field: Materials & Chem)" in headlines
    assert "Solid state battery with high energy density cathode! (cross-field: Materials & Chem)" not in headlines
    # Distinct capability is kept too.
    assert "Completely unrelated thermal interface coating (cross-field: Materials & Chem)" in headlines
    assert len(signals) == 2


def test_blank_capability_text_not_treated_as_mutual_duplicate(tmp_path, monkeypatch):
    """Two capabilities from unrelated papers that both lack 'capability' text
    normalize to the same empty string, but must NOT be deduped against each
    other -- SequenceMatcher(None, "", "").ratio() == 1.0 would otherwise
    silently drop one as a 'near-dup' even though nothing about them is
    actually similar except a missing field."""
    cap_a = _cap("placeholder", confidence=0.9, idx=0)
    del cap_a["capability"]
    cap_a["source_title"] = "Paper A"

    cap_b = _cap("placeholder", confidence=0.8, idx=1)
    del cap_b["capability"]
    cap_b["source_title"] = "Paper B"

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[cap_a, cap_b], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    # Both must be kept -- neither dropped as a false "near-dup" of the other.
    assert len(signals) == 2


def test_topn_env_override_to_one(tmp_path, monkeypatch):
    caps = [
        _cap("Solid-state battery cell with high energy density", confidence=0.9, idx=0),
        _cap("Improved thermal coating for turbine blades", confidence=0.5, idx=1),
        _cap("Novel catalyst for green ammonia synthesis", confidence=0.8, idx=2),
    ]
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=caps, cases=[dict(CASE)]
    )

    monkeypatch.setenv("THREADLINE_TOPN_PER_CASE", "1")

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    # highest confidence (0.9)
    assert signals[0]["headline"] == "Solid-state battery cell with high energy density (cross-field: Materials & Chem)"


def test_judge_score_drives_delta_not_maturity_or_confidence(tmp_path, monkeypatch):
    """High maturity + high extraction confidence, but a LOW judge score ->
    small delta (judge score is the relevance, confidence is not used)."""
    high_maturity_cap = _cap("High maturity low judge fit", maturity=5, confidence=0.95, idx=0)
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[high_maturity_cap], cases=[dict(CASE)]
    )

    # Judge returns a low relevance score despite high maturity/confidence.
    low_judge_reply = '{"score": 0.2, "rationale": "Marginal fit.", "mechanism": "Weak link."}'
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: low_judge_reply)

    correlate.run(use_judge=True, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    sig = signals[0]

    # delta = max(1, min(5, round(maturity * judge_score))) = max(1, round(5 * 0.2)) = 1
    assert sig["delta"] == 1
    assert sig["scores"]["judge"] == 0.2
    # Extraction confidence is preserved for provenance but did NOT drive delta.
    assert sig["scores"]["extraction_confidence"] == 0.95


def test_cross_field_suffix_does_not_defeat_dedupe(tmp_path, monkeypatch):
    """Two caps with IDENTICAL capability text but different `field` values --
    one same-field as the case (no suffix) and one cross-field (suffix) --
    must be deduped as near-identical: only one signal is kept.

    Regression for the dedupe key including the cross-field annotation
    (headline) instead of just the capability text: with the annotation
    baked in, SequenceMatcher ratio for this exact pair drops to ~0.8085,
    just under DEDUPE_RATIO=0.82, so both slipped through pre-fix.
    """
    same_field_cap = {
        "field": "Transport",  # matches CASE["from"] -> no cross-field suffix
        "capability": "Solid-state battery cell with high energy density cathode",
        "blocker_classes": ["energy.density"],
        "maturity": 2,
        "confidence": 0.9,
        "source_title": "Paper same-field",
        "source_url": "https://example.org/cap-same",
    }
    cross_field_cap = {
        "field": "Materials & Chem",  # != CASE["from"] -> cross-field suffix
        "capability": "Solid-state battery cell with high energy density cathode",
        "blocker_classes": ["energy.density"],
        "maturity": 2,
        "confidence": 0.85,
        "source_title": "Paper cross-field",
        "source_url": "https://example.org/cap-cross",
    }
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[same_field_cap, cross_field_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    # Higher-scoring (confidence 0.9) same-field candidate is kept.
    assert signals[0]["headline"] == "Solid-state battery cell with high energy density cathode"


def test_no_judge_no_semantic_signals_unchanged_except_capped(tmp_path, monkeypatch):
    """Default (no --judge, no --semantic): a single accepted candidate
    still produces exactly one signal, identical in shape to pre-Phase-4."""
    cap = _cap("Single candidate capability", maturity=3, confidence=0.7, idx=0)
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    sig = signals[0]
    assert sig["headline"] == "Single candidate capability (cross-field: Materials & Chem)"
    # delta = max(1, min(5, round(maturity * confidence))) = round(3 * 0.7) = 2
    assert sig["delta"] == 2
    assert sig["scores"]["judge"] is None
    assert sig["scores"]["extraction_confidence"] == 0.7

    # case score updated by delta
    cases = json.loads(cases_f.read_text())
    assert cases[0]["score"] == CASE["score"] + 2


# --- Direct unit tests for label resolution (_label_to_ids / _case_class_ids) ---
# These exercise the label-variant fallback logic in isolation, since prior
# correlate.run() integration tests only ever used exact canonical labels.

LABEL_TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density"},
        "manufacturing.precision": {"label": "Manufacturing precision & scale"},
    }
}


def test_label_to_ids_exact_label_match():
    label_map = correlate._label_to_ids(LABEL_TAX)
    case = {"blockerType": "Energy density"}
    assert correlate._case_class_ids(case, label_map) == ["energy.density"]


def test_label_to_ids_variant_match_via_norm_label():
    """A blockerType that differs only in case/whitespace from the canonical
    label doesn't hit the exact-match branch but resolves via norm(label)."""
    label_map = correlate._label_to_ids(LABEL_TAX)
    case = {"blockerType": "ENERGY   DENSITY"}
    assert correlate._case_class_ids(case, label_map) == ["energy.density"]


def test_label_to_ids_variant_match_via_norm_bid():
    """A reworded label ("Manufacturing precision" vs canonical "Manufacturing
    precision & scale") doesn't match the label or norm(label), but resolves
    via norm(bid) ("manufacturing.precision" -> "manufacturing precision")."""
    label_map = correlate._label_to_ids(LABEL_TAX)
    case = {"blockerType": "Manufacturing precision"}
    assert correlate._case_class_ids(case, label_map) == ["manufacturing.precision"]


def test_label_to_ids_unmapped_label_returns_empty_without_raising():
    label_map = correlate._label_to_ids(LABEL_TAX)
    case = {"blockerType": "Technical barrier"}
    assert correlate._case_class_ids(case, label_map) == []
    # Missing blockerType entirely must also degrade gracefully.
    assert correlate._case_class_ids({}, label_map) == []


def test_normalize_case_unlock_only_does_not_fill_blocker():
    """A bulk-schema case with 'unlock' but no 'why_stalled'/'blocker' must
    NOT have its blocker field filled from 'unlock' -- that's the solution
    text, not the obstacle. Regression: prior code fell back to `unlock`,
    leaving case['blocker'] == case['now'], both holding the solution text
    and the actual blocker missing entirely."""
    case = {
        "id": "bulk-1",
        "title": "Bulk Case",
        "field": "Energy",
        "unlock": "New catalyst solved the yield problem.",
    }
    correlate._normalize_case(case)

    assert case["blocker"] == ""
    assert case["blocker"] != case["now"]
    # 'now' still legitimately fills from unlock (that fallback is unaffected).
    assert case["now"] == "New catalyst solved the yield problem."


def test_normalize_case_prefers_why_stalled_over_unlock_for_blocker():
    """Sanity check the still-supported path: why_stalled (when present)
    fills blocker, not unlock."""
    case = {
        "id": "bulk-2",
        "title": "Bulk Case 2",
        "field": "Energy",
        "why_stalled": "Real blocker text here.",
        "unlock": "Solution text here.",
    }
    correlate._normalize_case(case)

    assert case["blocker"] == "Real blocker text here."
    assert case["now"] == "Solution text here."


def test_resolve_judge_workers_default_is_five():
    assert correlate._resolve_judge_workers(None) == 5


def test_resolve_judge_workers_explicit_arg_wins_over_env(monkeypatch):
    monkeypatch.setenv("THREADLINE_JUDGE_WORKERS", "10")
    assert correlate._resolve_judge_workers(7) == 7


def test_resolve_judge_workers_env_override(monkeypatch):
    monkeypatch.setenv("THREADLINE_JUDGE_WORKERS", "8")
    assert correlate._resolve_judge_workers(None) == 8


def test_resolve_judge_workers_malformed_env_falls_back_to_default(monkeypatch):
    """Malformed/non-numeric THREADLINE_JUDGE_WORKERS (e.g. a stray 'auto' or
    empty string from a wrapper script) must degrade to the documented
    default of 5 workers instead of raising ValueError and crashing a live
    --judge run."""
    monkeypatch.setenv("THREADLINE_JUDGE_WORKERS", "abc")
    assert correlate._resolve_judge_workers(None) == 5


def test_resolve_judge_workers_clamps_to_max_32(monkeypatch):
    monkeypatch.setenv("THREADLINE_JUDGE_WORKERS", "100")
    assert correlate._resolve_judge_workers(None) == 32


def test_run_warns_once_for_unmapped_blocker_types(tmp_path, monkeypatch, capsys):
    """A case with an unresolvable blockerType (e.g. "Technical barrier")
    can never taxonomy-match; correlate.run() must print a visible warning
    (mirroring the embedding-failure warning style) rather than silently
    dropping it from correlation."""
    unmapped_case = dict(CASE)
    unmapped_case["id"] = "unmapped-case"
    unmapped_case["blockerType"] = "Technical barrier"

    cap = _cap("Some capability", confidence=0.9, idx=0)
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[cap], cases=[dict(CASE), unmapped_case]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    out = capsys.readouterr().out
    assert "Technical barrier" in out
    assert "1" in out  # 1 case affected by this label


def test_run_ignores_non_list_blocker_classes_with_warning(tmp_path, monkeypatch, capsys):
    """A capability whose blocker_classes is a bare string (schema drift from
    a weaker/fallback LLM backend) must not silently match via
    set("energy.density") == {'e','n','r','g','y','.','d','s','i','t'} --
    it should be excluded from taxonomy matching (no signal) and print a
    visible warning, mirroring the unmapped-blockerType warning style."""
    bad_cap = _cap("Capability with malformed blocker_classes", confidence=0.9, idx=0)
    bad_cap["blocker_classes"] = "energy.density"  # bare string, not a list

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    # No taxonomy intersection possible -> no signal emitted, no crash.
    assert signals == []

    out = capsys.readouterr().out
    assert "non-list blocker_classes" in out
    assert "Capability with malformed blocker_classes" in out


def test_run_survives_null_maturity_with_warning(tmp_path, monkeypatch, capsys):
    """A capability with 'maturity: null' (an LLM extraction that only
    validates isinstance(rec, dict)) must not crash `round(cap.get('maturity',
    2) * relevance)` with a TypeError -- it should default maturity and print
    a warning, mirroring the non-list blocker_classes warning."""
    bad_cap = _cap("Capability with null maturity", confidence=0.9, idx=0)
    bad_cap["maturity"] = None

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric maturity" in out
    assert "Capability with null maturity" in out


def test_run_survives_non_numeric_confidence_with_warning(tmp_path, monkeypatch, capsys):
    """A capability with 'confidence: "high"' (a non-numeric string, not the
    absent key that cap.get('confidence', 0.5) is designed to handle) must
    not crash `relevance < accept_threshold` with a TypeError -- it should
    default confidence and print a warning."""
    bad_cap = _cap("Capability with non-numeric confidence", idx=0)
    bad_cap["confidence"] = "high"

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric confidence" in out
    assert "Capability with non-numeric confidence" in out


def test_run_survives_nan_string_maturity_with_warning(tmp_path, monkeypatch, capsys):
    """A capability with 'maturity: "nan"' must not crash `round(maturity *
    relevance)` with a ValueError -- float("nan") succeeds but is non-finite,
    so _cap_numeric must reject it just like non-numeric strings/None."""
    bad_cap = _cap("Capability with nan-string maturity", confidence=0.9, idx=0)
    bad_cap["maturity"] = "nan"

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric maturity" in out
    assert "Capability with nan-string maturity" in out


def test_run_survives_inf_string_confidence_with_warning(tmp_path, monkeypatch, capsys):
    """A capability with 'confidence: "inf"' must not silently bypass the
    `relevance < accept_threshold` reject check (any comparison against a
    non-finite float is False) -- it must be defaulted and warned about."""
    bad_cap = _cap("Capability with inf-string confidence", idx=0)
    bad_cap["confidence"] = "inf"

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric confidence" in out
    assert "Capability with inf-string confidence" in out


def test_run_survives_raw_float_nan_maturity_with_warning(tmp_path, monkeypatch, capsys):
    """A raw float nan (not a string) for maturity -- e.g. from a flaky LLM
    JSON backend that emits an actual NaN token -- must also be caught."""
    bad_cap = _cap("Capability with raw nan maturity", confidence=0.9, idx=0)
    bad_cap["maturity"] = float("nan")

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric maturity" in out
    assert "Capability with raw nan maturity" in out


def test_run_survives_raw_float_nan_confidence_with_warning(tmp_path, monkeypatch, capsys):
    """A raw float nan (not a string) for confidence must be caught too, and
    must not bypass the relevance < accept_threshold reject check."""
    bad_cap = _cap("Capability with raw nan confidence", idx=0)
    bad_cap["confidence"] = float("nan")

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1

    out = capsys.readouterr().out
    assert "non-numeric confidence" in out
    assert "Capability with raw nan confidence" in out


def test_run_ignores_unhashable_blocker_classes_elements_with_warning(tmp_path, monkeypatch, capsys):
    """A capability whose blocker_classes IS a list but contains an unhashable
    element (e.g. a nested list -- plausible malformed-JSON shape from a
    degraded LLM backend) must not crash `set(raw_bc)` with a TypeError --
    it should be excluded from taxonomy matching (no signal) and print a
    visible warning."""
    bad_cap = _cap("Capability with unhashable blocker_classes element", confidence=0.9, idx=0)
    bad_cap["blocker_classes"] = [["energy.density"]]

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    # No taxonomy intersection possible -> no signal emitted, no crash.
    assert signals == []

    out = capsys.readouterr().out
    assert "unhashable blocker_classes" in out
    assert "Capability with unhashable blocker_classes element" in out


def test_run_survives_non_numeric_score_defaults_status(tmp_path, monkeypatch):
    """A hand-edited case with score="80" (a string, per CLAUDE.md's
    documented hand-edit workflow) must not crash the final `s >= 80`
    status-derivation comparison chain with a TypeError -- it should be
    coerced (or defaulted) and the run must complete, writing all output
    files instead of discarding the whole batch."""
    case = dict(CASE)
    case["score"] = "80"
    cap = _cap("Some capability", confidence=0.9, idx=0)

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[cap], cases=[case]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    cases = json.loads(cases_f.read_text())
    assert cases[0]["status"] in {"revived", "motion", "watch", "stalled"}


def test_run_survives_non_numeric_impact_score_when_score_absent(tmp_path, monkeypatch):
    """A case with no 'score' field and a non-numeric 'impactScore' must not
    crash the status-derivation loop -- it should default to 0 (stalled)
    instead of aborting the whole run before any output is written."""
    case = dict(CASE)
    del case["score"]
    case["impactScore"] = "not-a-number"
    # blockerType has no taxonomy match, and no --semantic, so no candidate
    # is generated -> case["score"] is never set by the by_case loop, and
    # the final status-derivation loop must fall through to impactScore.
    case["blockerType"] = "Unmatched blocker type"
    cap = _cap("Some capability", confidence=0.9, idx=0)

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[cap], cases=[case]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    cases = json.loads(cases_f.read_text())
    assert cases[0]["status"] == "stalled"


def test_run_survives_missing_field_key(tmp_path, monkeypatch):
    """A capability record missing the 'field' key entirely (the LLM's JSON
    simply omits it) must not crash `cap['field'] != case['from']` /
    `cap['field']` in the headline with a KeyError."""
    bad_cap = _cap("Capability with no field key", confidence=0.9, idx=0)
    del bad_cap["field"]

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    assert signals[0]["headline"].startswith("Capability with no field key")
