"""eval_matcher.py — golden-set precision/recall harness for the structural
taxonomy-intersection matcher in pipeline/correlate.py.

Loads data/eval_pairs.json (hand-labeled {case_id, cap, label} rows) and runs
the CURRENT structural matcher (exact taxonomy blocker-class id intersection,
same as correlate.run): predict match = bool(cap.blocker_classes & case_ids),
where case_ids = taxonomy ids for the case's blockerType label.

No LLM calls by default. stdlib only.

Optional --judge flag also calls the real judge (pipeline.correlate._judge)
on structural candidates and uses score>=0.4 as the predicted match (matching
pipeline.correlate's tuned production default); this uses API quota and is
not run by default.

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
    from .correlate import (SEMANTIC_TAU, _cap_text, _case_blocker_text,
                            _case_class_ids, _judge, _label_to_ids,
                            _normalize_case)
except ImportError:  # pragma: no cover - fallback if relative import unavailable
    embeddings = None  # type: ignore[assignment]
    SEMANTIC_TAU = 0.72

    def _label_to_ids(tax: dict) -> dict[str, list[str]]:
        m: dict[str, list[str]] = {}
        for bid, meta in tax["blocker_classes"].items():
            m.setdefault(meta["label"], []).append(bid)
        return m

    def _case_class_ids(case: dict, label_map: dict) -> list[str]:  # pragma: no cover
        return label_map.get(case.get("blockerType", ""), [])

    def _judge(case: dict, cap: dict) -> dict:  # pragma: no cover - fallback
        return {"score": 0.0, "rationale": "", "mechanism": ""}

    def _case_blocker_text(case: dict) -> str:  # pragma: no cover - fallback
        return f"{case.get('title', '')} {case.get('blocker', '')}".strip()

    def _cap_text(cap: dict) -> str:  # pragma: no cover - fallback
        return f"{cap.get('capability', '')} {cap.get('source_title', '')}".strip()

    def _normalize_case(case: dict) -> dict:  # pragma: no cover - fallback
        if not case.get("from"):
            case["from"] = case.get("field") or case.get("from") or ""
        if not case.get("blocker"):
            case["blocker"] = case.get("why_stalled") or ""
        if not case.get("now"):
            case["now"] = case.get("unlock") or ""
        case.setdefault("then", "")
        return case

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVAL_PAIRS = DATA / "eval_pairs.json"
CASES = DATA / "cases.json"
TAXONOMY = ROOT / "taxonomy.json"


def predict(cap: dict, case: dict, label_map: dict[str, list[str]]) -> bool:
    cap_classes = set(cap.get("blocker_classes", []))
    case_ids = set(_case_class_ids(case, label_map))
    return bool(cap_classes & case_ids)


def predict_semantic(cap: dict, case: dict, cap_vec: list[float], case_vec: list[float]) -> bool:
    """True if cosine(cap_vec, case_vec) >= SEMANTIC_TAU (pure-python, no network)."""
    return embeddings.cosine(cap_vec, case_vec) >= SEMANTIC_TAU


def run(use_judge: bool = False, use_semantic: bool = False,
        threshold: float = 0.4, tau: float | None = None,
        verbose: bool = False) -> dict:
    tax = json.loads(TAXONOMY.read_text())
    cases = json.loads(CASES.read_text())
    for _c in cases:
        _normalize_case(_c)
    pairs = json.loads(EVAL_PAIRS.read_text())
    label_map = _label_to_ids(tax)
    cases_by_id = {c["id"]: c for c in cases}
    tau = SEMANTIC_TAU if tau is None else tau

    if use_judge:
        print(f"[eval] --judge: calling the real judge per candidate pair "
              f"(uses API quota); accept threshold={threshold}")

    cap_vecs: dict = {}
    case_vecs: dict = {}
    if use_semantic:
        print("[eval] --semantic: embedding case blockers + capability texts "
              f"(provider via THREADLINE_EMBED, tau={tau})")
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
    rows_dbg = []

    for row in pairs:
        case_id = row["case_id"]
        case = cases_by_id.get(case_id)
        if case is None:
            missing.append(case_id)
            continue

        tax_hit = predict(row["cap"], case, label_map)
        cos = None
        if use_semantic:
            cap_vec = cap_vecs.get(id(row))
            case_vec = case_vecs.get(id(row))
            if cap_vec is not None and case_vec is not None:
                cos = embeddings.cosine(cap_vec, case_vec)
        sem_hit = use_semantic and cos is not None and cos >= tau
        candidate = tax_hit or sem_hit

        jscore = None
        if use_judge and candidate:
            jscore = _judge(case, row["cap"])["score"]
        predicted = candidate and (jscore is None or jscore >= threshold)
        actual = bool(row["label"])

        if predicted and actual:
            tp += 1
        elif predicted and not actual:
            fp += 1
        elif not predicted and actual:
            fn += 1
        else:
            tn += 1

        rows_dbg.append((case_id, actual, tax_hit, cos, jscore, predicted))

    if verbose:
        print("\n  per-pair (stage = where a true match is lost)")
        print(f"  {'case_id':<10} {'act':<4} {'tax':<4} {'cos':<6} {'judge':<6} {'pred':<5} stage")
        for cid, actual, tax_hit, cos, jscore, predicted in rows_dbg:
            cos_s = f"{cos:.3f}" if cos is not None else "  -  "
            j_s = f"{jscore:.2f}" if jscore is not None else "  -  "
            stage = ""
            if actual and not predicted:
                if not (tax_hit or (cos is not None and cos >= tau)):
                    stage = "MISS:candidate (tau too high)"
                else:
                    stage = "MISS:judge (gate too strict)"
            elif not actual and predicted:
                stage = "FALSE POSITIVE"
            print(f"  {cid:<10} {str(actual):<4} {str(bool(tax_hit)):<4} "
                  f"{cos_s:<6} {j_s:<6} {str(predicted):<5} {stage}")
        print()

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
                         "(score>=0.4 -> predicted match); uses API quota")
    p.add_argument("--semantic", action="store_true",
                    help="widen candidates with embedding cosine similarity "
                         "(predicted = taxonomy OR cosine>=tau); "
                         "requires a live embedding provider (e.g. ollama)")
    p.add_argument("--threshold", type=float, default=0.4,
                    help="judge accept threshold (default 0.4, matching "
                         "pipeline.correlate's tuned production default); "
                         "lower to recover recall")
    p.add_argument("--tau", type=float, default=None,
                    help="override semantic cosine threshold (default THREADLINE_SEMANTIC_TAU)")
    p.add_argument("--verbose", action="store_true",
                    help="per-pair breakdown showing which stage drops each true match")
    a = p.parse_args()
    run(a.judge, a.semantic, a.threshold, a.tau, a.verbose)
