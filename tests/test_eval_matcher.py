"""Tests for pipeline/eval_matcher.py — the golden-set precision/recall/F1
harness for the structural taxonomy-intersection matcher.

Structural mode only (predict() using taxonomy blocker-class intersection);
no LLM/embedding calls, deterministic. Follows the same monkeypatch-module-
path pattern used in tests/test_correlate_topn.py / test_correlate_semantic.py.
"""
from __future__ import annotations

import json

import pipeline.eval_matcher as eval_matcher


TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density"},
        "manufacturing.precision": {"label": "Manufacturing precision & scale"},
    }
}


def _case(case_id: str, blocker_type: str) -> dict:
    return {
        "id": case_id,
        "title": f"Case {case_id}",
        "blockerType": blocker_type,
        "from": "Transport",
        "score": 50,
    }


def _pair(case_id: str, blocker_classes: list[str], label: bool) -> dict:
    return {
        "case_id": case_id,
        "cap": {
            "capability": f"capability for {case_id}",
            "field": "Materials & Chem",
            "blocker_classes": blocker_classes,
            "maturity": 3,
            "confidence": 0.8,
            "source_title": "Some paper",
            "source_url": "https://example.org/eval/x",
        },
        "label": label,
    }


def _setup(tmp_path, monkeypatch, cases, pairs, tax=None):
    (tmp_path / "taxonomy.json").write_text(json.dumps(tax or TAX))
    cases_f = tmp_path / "cases.json"
    pairs_f = tmp_path / "eval_pairs.json"
    cases_f.write_text(json.dumps(cases))
    pairs_f.write_text(json.dumps(pairs))

    monkeypatch.setattr(eval_matcher, "TAXONOMY", tmp_path / "taxonomy.json")
    monkeypatch.setattr(eval_matcher, "CASES", cases_f)
    monkeypatch.setattr(eval_matcher, "EVAL_PAIRS", pairs_f)
    return cases_f, pairs_f


def test_precision_recall_f1_confusion_matrix_arithmetic(tmp_path, monkeypatch):
    """Hand-built fixture with known TP/FP/FN/TN counts."""
    cases = [
        _case("c-tp", "Energy density"),   # taxonomy match, label True  -> TP
        _case("c-fp", "Energy density"),   # taxonomy match, label False -> FP
        _case("c-fn", "Technical barrier"),  # no taxonomy match, label True -> FN
        _case("c-tn", "Technical barrier"),  # no taxonomy match, label False -> TN
    ]
    pairs = [
        _pair("c-tp", ["energy.density"], True),
        _pair("c-fp", ["energy.density"], False),
        _pair("c-fn", ["energy.density"], True),
        _pair("c-tn", ["energy.density"], False),
    ]
    _setup(tmp_path, monkeypatch, cases, pairs)

    result = eval_matcher.run(use_judge=False, use_semantic=False)

    assert result["tp"] == 1
    assert result["fp"] == 1
    assert result["fn"] == 1
    assert result["tn"] == 1
    assert result["precision"] == 0.5  # tp / (tp+fp) = 1/2
    assert result["recall"] == 0.5  # tp / (tp+fn) = 1/2
    assert result["f1"] == 0.5


def test_missing_case_id_is_skipped_not_counted(tmp_path, monkeypatch, capsys):
    """A pair whose case_id isn't in cases.json is reported via `missing`
    and skipped entirely -- not silently counted as TN, and no crash."""
    cases = [_case("c-tp", "Energy density")]
    pairs = [
        _pair("c-tp", ["energy.density"], True),           # normal TP
        _pair("ghost-case-id", ["energy.density"], True),  # unknown case_id
    ]
    _setup(tmp_path, monkeypatch, cases, pairs)

    result = eval_matcher.run(use_judge=False, use_semantic=False)

    # Only the one valid pair is scored; the missing one contributes to none
    # of tp/fp/fn/tn.
    assert result["tp"] + result["fp"] + result["fn"] + result["tn"] == 1
    assert result["tp"] == 1

    out = capsys.readouterr().out
    assert "ghost-case-id" in out
    assert "WARNING" in out


def test_predict_uses_label_variant_resolution_like_correlate(tmp_path, monkeypatch):
    """A case with a reworded (variant) blockerType label -- not the exact
    canonical taxonomy label -- must still produce a taxonomy hit via the
    same _case_class_ids/_label_to_ids resolution correlate.py uses, so eval
    and production never silently diverge."""
    label_map = eval_matcher._label_to_ids(TAX)

    case_exact = _case("c-exact", "Energy density")
    case_variant = _case("c-variant", "Manufacturing precision")  # variant of
    # canonical "Manufacturing precision & scale" -> resolves via norm(bid)
    case_unmapped = _case("c-unmapped", "Technical barrier")

    cap_energy = {"blocker_classes": ["energy.density"]}
    cap_manufacturing = {"blocker_classes": ["manufacturing.precision"]}

    assert eval_matcher.predict(cap_energy, case_exact, label_map) is True
    assert eval_matcher.predict(cap_manufacturing, case_variant, label_map) is True
    # Unmapped label resolves to no taxonomy ids -> never a match, never raises.
    assert eval_matcher.predict(cap_manufacturing, case_unmapped, label_map) is False
    assert eval_matcher.predict(cap_energy, case_unmapped, label_map) is False
