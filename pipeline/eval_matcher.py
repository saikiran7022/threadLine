"""eval_matcher.py — golden-set precision/recall harness for the structural
taxonomy-intersection matcher in pipeline/correlate.py.

Loads data/eval_pairs.json (hand-labeled {case_id, cap, label} rows) and runs
the CURRENT structural matcher (exact taxonomy blocker-class id intersection,
same as correlate.run): predict match = bool(cap.blocker_classes & case_ids),
where case_ids = taxonomy ids for the case's blockerType label.

No LLM calls by default. stdlib only.

Optional --judge flag also calls the real judge (pipeline.correlate._judge)
on structural candidates and uses score>=0.5 as the predicted match; this
uses API quota and is not run by default.

Optional --semantic flag widens the candidate set: predicted match = taxonomy
intersection OR cosine(cap, case) >= THREADLINE_SEMANTIC_TAU (via
pipeline.embeddings). This calls the embedding provider (ollama by default)
for every case + cap text and is NOT run by default — it needs a live
embedding backend.

Usage:
    python3 -m pipeline.eval_matcher
    python3 -m pipeline.eval_matcher --judge
    python3 -m pipeline.eval_matcher --semantic
    python3 -m pipeline.eval_matcher --semantic --judge
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from . import embeddings
    from .correlate import SEMANTIC_TAU, _cap_text, _case_blocker_text, _judge, _label_to_ids
except ImportError:  # pragma: no cover - fallback if relative import unavailable
    embeddings = None  # type: ignore[assignment]
    SEMANTIC_TAU = 0.72

    def _label_to_ids(tax: dict) -> dict[str, list[str]]:
        m: dict[str, list[str]] = {}
        for bid, meta in tax["blocker_classes"].items():
            m.setdefault(meta["label"], []).append(bid)
        return m

    def _judge(case: dict, cap: dict) -> dict:  # pragma: no cover - fallback
        return {"score": 0.0, "rationale": "", "mechanism": ""}

    def _case_blocker_text(case: dict) -> str:  # pragma: no cover - fallback
        return f"{case.get('title', '')} {case.get('blocker', '')}".strip()

    def _cap_text(cap: dict) -> str:  # pragma: no cover - fallback
        return f"{cap.get('capability', '')} {cap.get('source_title', '')}".strip()

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVAL_PAIRS = DATA / "eval_pairs.json"
CASES = DATA / "cases.json"
TAXONOMY = ROOT / "taxonomy.json"


def predict(cap: dict, case: dict, label_map: dict[str, list[str]]) -> bool:
    cap_classes = set(cap.get("blocker_classes", []))
    case_ids = set(label_map.get(case["blockerType"], []))
    return bool(cap_classes & case_ids)


def predict_semantic(cap: dict, case: dict, cap_vec: list[float], case_vec: list[float]) -> bool:
    """True if cosine(cap_vec, case_vec) >= SEMANTIC_TAU (pure-python, no network)."""
    return embeddings.cosine(cap_vec, case_vec) >= SEMANTIC_TAU


def run(use_judge: bool = False, use_semantic: bool = False) -> dict:
    tax = json.loads(TAXONOMY.read_text())
    cases = json.loads(CASES.read_text())
    pairs = json.loads(EVAL_PAIRS.read_text())
    label_map = _label_to_ids(tax)
    cases_by_id = {c["id"]: c for c in cases}

    if use_judge:
        print("[eval] --judge: calling the real judge per candidate pair (uses API quota)")

    cap_vecs: dict = {}
    case_vecs: dict = {}
    if use_semantic:
        print("[eval] --semantic: embedding case blockers + capability texts "
              f"(provider via THREADLINE_EMBED, tau={SEMANTIC_TAU})")
        case_texts = [_case_blocker_text(cases_by_id[r["case_id"]]) for r in pairs
                       if r["case_id"] in cases_by_id]
        cap_texts = [_cap_text(r["cap"]) for r in pairs if r["case_id"] in cases_by_id]
        case_vectors = embeddings.embed(case_texts)
        cap_vectors = embeddings.embed(cap_texts)
        valid_rows = [r for r in pairs if r["case_id"] in cases_by_id]
        for row, cv, kv in zip(valid_rows, case_vectors, cap_vectors):
            case_vecs[id(row)] = cv
            cap_vecs[id(row)] = kv

    tp = fp = fn = tn = 0
    missing = []

    for row in pairs:
        case_id = row["case_id"]
        case = cases_by_id.get(case_id)
        if case is None:
            missing.append(case_id)
            continue

        predicted = predict(row["cap"], case, label_map)
        if use_semantic and not predicted:
            cap_vec = cap_vecs.get(id(row))
            case_vec = case_vecs.get(id(row))
            if cap_vec is not None and case_vec is not None:
                predicted = predict_semantic(row["cap"], case, cap_vec, case_vec)
        if use_judge and predicted:
            judge_result = _judge(case, row["cap"])
            predicted = judge_result["score"] >= 0.5
        actual = bool(row["label"])

        if predicted and actual:
            tp += 1
        elif predicted and not actual:
            fp += 1
        elif not predicted and actual:
            fn += 1
        else:
            tn += 1

    if missing:
        print(f"[eval] WARNING: {len(missing)} rows reference unknown case_id(s): {missing}")

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    total = tp + fp + fn + tn

    parts = ["structural"]
    if use_semantic:
        parts.append("semantic")
    if use_judge:
        parts.append("judge")
    label = " + ".join(parts) if len(parts) > 1 else "structural taxonomy-intersection matcher (pipeline/correlate.py baseline)"
    print(f"[eval] {label}")
    print(f"[eval] pairs evaluated: {total}")
    print()
    print(f"  precision: {precision:.3f}")
    print(f"  recall:    {recall:.3f}")
    print(f"  f1:        {f1:.3f}")
    print()
    print("  confusion matrix")
    print("                 actual=True  actual=False")
    print(f"  pred=True       TP={tp:<6d}    FP={fp:<6d}")
    print(f"  pred=False      FN={fn:<6d}    TN={tn:<6d}")

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--judge", action="store_true",
                    help="also call the real judge on structural candidates "
                         "(score>=0.5 -> predicted match); uses API quota")
    p.add_argument("--semantic", action="store_true",
                    help="widen candidates with embedding cosine similarity "
                         "(predicted = taxonomy OR cosine>=THREADLINE_SEMANTIC_TAU); "
                         "requires a live embedding provider (e.g. ollama)")
    a = p.parse_args()
    run(a.judge, a.semantic)
