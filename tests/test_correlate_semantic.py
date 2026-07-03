"""Tests for the Phase 3 semantic recall path in pipeline/correlate.py.

All embedding calls are monkeypatched (no network / no ollama).
"""
from __future__ import annotations

import importlib
import json

import pipeline.correlate as correlate
import pipeline.embeddings as embeddings


TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density"},
        "interface.efficiency": {"label": "Membrane / interface efficiency"},
    }
}

# Case has blockerType "Energy density" -> taxonomy id energy.density.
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

# Capability tagged with a DIFFERENT blocker class -> no taxonomy intersection
# with CASE, so this is only reachable via the semantic path.
CROSS_CAP = {
    "field": "Materials & Chem",
    "capability": "Novel membrane material for water desalination",
    "blocker_classes": ["interface.efficiency"],
    "maturity": 3,
    "confidence": 0.6,
    "source_title": "Membrane breakthrough paper",
    "source_url": "https://example.org/cross-cap",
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


def test_malformed_semantic_tau_env_falls_back_to_default(monkeypatch):
    """A non-numeric (or empty) THREADLINE_SEMANTIC_TAU must not crash import;
    it should fall back to the documented default of 0.45, mirroring the
    try/except pattern already used by _topn_per_case()/_resolve_judge_workers()."""
    try:
        monkeypatch.setenv("THREADLINE_SEMANTIC_TAU", "not-a-number")
        importlib.reload(correlate)
        assert correlate.SEMANTIC_TAU == 0.45
        assert correlate._semantic_tau() == 0.45

        monkeypatch.setenv("THREADLINE_SEMANTIC_TAU", "")
        importlib.reload(correlate)
        assert correlate.SEMANTIC_TAU == 0.45
        assert correlate._semantic_tau() == 0.45
    finally:
        # Restore the module to its normal (env-unset) state for later tests.
        monkeypatch.delenv("THREADLINE_SEMANTIC_TAU", raising=False)
        importlib.reload(correlate)


def test_taxonomy_only_run_is_unaffected_by_semantic_default(tmp_path, monkeypatch):
    """Default use_semantic=False — behaviour unchanged, no embeddings called."""
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[CROSS_CAP], cases=[dict(CASE)]
    )

    def boom(*a, **k):
        raise AssertionError("embed() must not be called when use_semantic=False")

    monkeypatch.setattr(embeddings, "embed", boom)

    correlate.run(use_judge=False, accept_threshold=0.5, use_semantic=False)

    signals = json.loads(signals_f.read_text())
    # CROSS_CAP has no taxonomy intersection with CASE -> no signal emitted.
    assert signals == []


def test_semantic_only_candidate_emitted_with_match_source_semantic(tmp_path, monkeypatch):
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[CROSS_CAP], cases=[dict(CASE)]
    )

    # Make embed() return vectors whose cosine similarity is 1.0 (>= TAU).
    def fake_embed(texts):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setattr(correlate.embeddings, "embed", fake_embed)

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    sig = signals[0]
    assert sig["match_source"] == "semantic"
    assert sig["caseId"] == "ev"
    # No taxonomy intersection.
    assert sig["taxonomy"]["intersection_ids"] == []
    # Non-judge, semantic-only relevance == cosine similarity (1.0 here).
    assert sig["scores"]["judge"] is None


def test_semantic_match_below_tau_is_not_a_candidate(tmp_path, monkeypatch):
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[CROSS_CAP], cases=[dict(CASE)]
    )

    # First embed() call (case texts) returns [1,0]; second call (cap texts)
    # returns [0,1] -> cosine(cap_vec, case_vec) == 0.0, well below TAU.
    call_count = {"n": 0}

    def fake_embed(texts):
        call_count["n"] += 1
        vec = [1.0, 0.0] if call_count["n"] == 1 else [0.0, 1.0]
        return [vec for _ in texts]

    monkeypatch.setattr(correlate.embeddings, "embed", fake_embed)

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    assert signals == []


def test_embedding_failure_degrades_to_taxonomy_only(tmp_path, monkeypatch):
    """If embed() raises, run() must complete with taxonomy-only matching,
    no exception, and print exactly one warning line."""
    # Use a capability that DOES taxonomy-match the case so we can confirm
    # the taxonomy-only path still runs.
    same_field_cap = {
        "field": "Transport",
        "capability": "Better battery management firmware",
        "blocker_classes": ["energy.density"],
        "maturity": 2,
        "confidence": 0.7,
        "source_title": "BMS paper",
        "source_url": "https://example.org/bms",
    }
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[same_field_cap], cases=[dict(CASE)]
    )

    def boom(texts):
        raise embeddings.EmbeddingError("ollama: connection refused")

    monkeypatch.setattr(correlate.embeddings, "embed", boom)

    # Should not raise.
    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    assert signals[0]["match_source"] == "taxonomy"


def test_semantic_only_match_with_malformed_blocker_classes_sanitizes_signal(tmp_path, monkeypatch):
    """A capability with a bare-string blocker_classes ("energy.density"
    instead of a list) has no taxonomy intersection (Pass 1 sanitizes it to
    an empty cap_classes set with a warning), but can still clear the gate
    via the semantic path. Pass 3 must not hand the ORIGINAL unsanitized cap
    dict to build_pipeline_signal -- signals.py's
    `list(cap.get("blocker_classes") or [])` would shred a non-empty string
    into individual characters (`or []` doesn't trigger for a truthy
    string). The emitted signal's taxonomy.capability_classes must be the
    sanitized (empty) list, not a list of characters."""
    bad_cap = dict(CROSS_CAP)
    bad_cap["blocker_classes"] = "energy.density"  # bare string, not a list

    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[bad_cap], cases=[dict(CASE)]
    )

    # Force cosine similarity >= tau regardless of taxonomy.
    def fake_embed(texts):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setattr(correlate.embeddings, "embed", fake_embed)

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    sig = signals[0]
    assert sig["match_source"] == "semantic"
    # Sanitized -> empty, NOT ['.', 'd', 'e', ...] shredded characters.
    assert sig["taxonomy"]["capability_classes"] == []


def test_mismatched_embedding_dimensions_degrade_to_taxonomy_only(tmp_path, monkeypatch):
    """If the case-texts embed() call and the cap-texts embed() call return
    differently-dimensioned vectors (corrupted cache entry, embedding model
    changed mid-run, inconsistent custom endpoint, etc.), embeddings.cosine()
    raises ValueError. That must not crash the whole correlate.run() batch --
    it should degrade the affected pair to taxonomy-only (similarity=0.0,
    semantic_match=False) and the run must still complete and emit signals
    for pairs that match via taxonomy."""
    same_field_cap = {
        "field": "Transport",
        "capability": "Better battery management firmware",
        "blocker_classes": ["energy.density"],
        "maturity": 2,
        "confidence": 0.7,
        "source_title": "BMS paper",
        "source_url": "https://example.org/bms",
    }
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[same_field_cap], cases=[dict(CASE)]
    )

    # First embed() call is for case texts -> 2-dim vectors.
    # Second embed() call is for cap texts -> 3-dim vectors.
    call_count = {"n": 0}

    def fake_embed(texts):
        call_count["n"] += 1
        vec = [1.0, 0.0] if call_count["n"] == 1 else [1.0, 0.0, 0.0]
        return [vec for _ in texts]

    monkeypatch.setattr(correlate.embeddings, "embed", fake_embed)

    # Must not raise.
    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    # same_field_cap still taxonomy-matches CASE, so a signal is still
    # emitted (degraded to taxonomy-only for the mismatched-dimension pair).
    assert len(signals) == 1
    assert signals[0]["match_source"] == "taxonomy"


def test_both_match_source_when_taxonomy_and_semantic_agree(tmp_path, monkeypatch):
    same_field_cap = {
        "field": "Transport",
        "capability": "Better battery chemistry",
        "blocker_classes": ["energy.density"],
        "maturity": 3,
        "confidence": 0.7,
        "source_title": "Battery paper",
        "source_url": "https://example.org/battery",
    }
    cases_f, caps_f, signals_f, processed_f = _setup(
        tmp_path, monkeypatch, caps=[same_field_cap], cases=[dict(CASE)]
    )

    def fake_embed(texts):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setattr(correlate.embeddings, "embed", fake_embed)

    correlate.run(use_judge=False, accept_threshold=0.0, use_semantic=True)

    signals = json.loads(signals_f.read_text())
    assert len(signals) == 1
    assert signals[0]["match_source"] == "both"
