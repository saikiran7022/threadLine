"""sweep_thresholds.py — grid-search semantic tau + judge threshold against the
golden eval set in data/eval_pairs.json.

Why this exists: pipeline/eval_matcher.py runs ONE (tau, threshold) combo per
invocation, and re-running it for a grid would re-call the judge LLM for every
cell (wasteful — a judge score depends only on (case, cap), never on tau or
threshold; a cosine depends only on the two texts).

This script computes, ONCE per eval pair:
  - taxonomy hit (bool, no network)
  - cosine similarity (via pipeline.embeddings, disk-cached — no network on repeat)
  - judge score (ONE call to pipeline.correlate._judge per pair)

...persists that matrix to data/sweep_cache.json, then grid-searches
(tau, threshold) purely in memory. Reruns with an existing sweep_cache.json
make ZERO new LLM calls.

Usage:
    .venv/bin/python -m scripts.sweep_thresholds            # build cache if missing, sweep
    .venv/bin/python -m scripts.sweep_thresholds --rebuild  # force recompute judge+cosine
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from pipeline import embeddings
from pipeline.correlate import _cap_text, _case_blocker_text, _judge, _label_to_ids

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EVAL_PAIRS = DATA / "eval_pairs.json"
CASES = DATA / "cases.json"
TAXONOMY = ROOT / "taxonomy.json"
SWEEP_CACHE = DATA / "sweep_cache.json"

TAU_GRID = [0.45, 0.48, 0.50, 0.52, 0.55, 0.58, 0.60]
THRESHOLD_GRID = [0.15, 0.20, 0.25, 0.30, 0.40, 0.50]


def predict(cap: dict, case: dict, label_map: dict[str, list[str]]) -> bool:
    cap_classes = set(cap.get("blocker_classes", []))
    case_ids = set(label_map.get(case["blockerType"], []))
    return bool(cap_classes & case_ids)


_FINGERPRINT_FILES = (EVAL_PAIRS, CASES, TAXONOMY)


def _fingerprint() -> str:
    """Lightweight mtime+size fingerprint of the source files the cached
    matrix is derived from (data/eval_pairs.json + data/cases.json +
    taxonomy.json).

    The module docstring's invariant -- a judge score depends only on
    (case, cap), a cosine only on the two texts -- is exactly what makes
    caching safe in the first place, but only as long as neither source
    file has changed since the cache was written. Comparing this
    fingerprint on load lets us detect that instead of silently trusting a
    possibly-stale sweep_cache.json (same technique as
    scripts/recorrelate_loop.py's own `_fingerprint()`/`_reconcile_state()`).
    """
    parts = []
    for p in _FINGERPRINT_FILES:
        try:
            st = p.stat()
            parts.append(f"{p.name}:{st.st_size}:{int(st.st_mtime)}")
        except FileNotFoundError:
            parts.append(f"{p.name}:missing")
    return "|".join(parts)


def build_matrix(rebuild: bool = False) -> list[dict]:
    """Compute (or load) the per-pair matrix: tax_hit, cosine, judge_score."""
    fingerprint = _fingerprint()
    if SWEEP_CACHE.is_file() and not rebuild:
        cached_raw = json.loads(SWEEP_CACHE.read_text())
        # Back-compat: pre-fingerprint sweep_cache.json files are a bare
        # list with nothing to validate against -- treat those as
        # unverifiable (i.e. stale) rather than silently trusting them.
        if isinstance(cached_raw, dict) and "matrix" in cached_raw:
            cached_fingerprint = cached_raw.get("fingerprint")
            cached_matrix = cached_raw["matrix"]
        else:
            cached_fingerprint = None
            cached_matrix = cached_raw

        if cached_fingerprint == fingerprint:
            print(f"[sweep] loaded cached matrix for {len(cached_matrix)} pairs from {SWEEP_CACHE}")
            return cached_matrix

        print(f"[sweep] WARNING: {SWEEP_CACHE.name} is stale — "
              f"{EVAL_PAIRS.name}/{CASES.name}/{TAXONOMY.name} changed (or this cache predates "
              f"fingerprinting) since the matrix was computed. Rebuilding "
              f"(judge + cosine) rather than trusting stale values.")

    tax = json.loads(TAXONOMY.read_text())
    cases = json.loads(CASES.read_text())
    pairs = json.loads(EVAL_PAIRS.read_text())
    label_map = _label_to_ids(tax)
    cases_by_id = {c["id"]: c for c in cases}

    valid = [r for r in pairs if r["case_id"] in cases_by_id]
    if len(valid) != len(pairs):
        missing = [r["case_id"] for r in pairs if r["case_id"] not in cases_by_id]
        print(f"[sweep] WARNING: skipping pairs with unknown case_id(s): {missing}")

    print(f"[sweep] embedding {len(valid)} case-blocker texts + {len(valid)} cap texts "
          f"(disk-cached via pipeline.embeddings)")
    case_texts = [_case_blocker_text(cases_by_id[r["case_id"]]) for r in valid]
    cap_texts = [_cap_text(r["cap"]) for r in valid]
    case_vectors = embeddings.embed(case_texts)
    cap_vectors = embeddings.embed(cap_texts)

    matrix: list[dict] = []
    for i, (row, case_vec, cap_vec) in enumerate(zip(valid, case_vectors, cap_vectors)):
        case = cases_by_id[row["case_id"]]
        tax_hit = predict(row["cap"], case, label_map)
        cos = embeddings.cosine(cap_vec, case_vec)

        print(f"[sweep] judging pair {i + 1}/{len(valid)}: "
              f"case={row['case_id']!r} label={row['label']} ...", end=" ", flush=True)
        jresult = _judge(case, row["cap"])
        jscore = jresult["score"]
        print(f"tax={tax_hit} cos={cos:.3f} judge={jscore:.3f}")

        matrix.append({
            "case_id": row["case_id"],
            "label": bool(row["label"]),
            "tax_hit": tax_hit,
            "cosine": cos,
            "judge_score": jscore,
        })

    SWEEP_CACHE.write_text(json.dumps({"fingerprint": fingerprint, "matrix": matrix}, indent=1))
    print(f"[sweep] wrote matrix for {len(matrix)} pairs to {SWEEP_CACHE}")
    return matrix


def evaluate_cell(matrix: list[dict], tau: float, threshold: float) -> dict:
    tp = fp = fn = tn = 0
    for row in matrix:
        candidate = row["tax_hit"] or (row["cosine"] >= tau)
        predicted = candidate and (row["judge_score"] >= threshold)
        actual = row["label"]
        if predicted and actual:
            tp += 1
        elif predicted and not actual:
            fp += 1
        elif not predicted and actual:
            fn += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "tau": tau, "threshold": threshold,
        "precision": precision, "recall": recall, "f1": f1,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


def sweep(matrix: list[dict]) -> list[dict]:
    results = []
    for tau in TAU_GRID:
        for threshold in THRESHOLD_GRID:
            results.append(evaluate_cell(matrix, tau, threshold))
    results.sort(key=lambda r: r["f1"], reverse=True)
    return results


def pick_winner(results: list[dict]) -> dict:
    """Selection rule: among cells with precision >= 0.90, pick the one with
    highest recall; tie-break by higher f1, then higher tau (fewer candidates
    = less production quota), then higher threshold.

    If no cell reaches precision >= 0.90, fall back to max-f1 and flag it.
    """
    eligible = [r for r in results if r["precision"] >= 0.90]
    if eligible:
        eligible.sort(key=lambda r: (r["recall"], r["f1"], r["tau"], r["threshold"]), reverse=True)
        return eligible[0]

    print("\n[sweep] WARNING: NO cell reaches precision >= 0.90 on this eval set.")
    print("[sweep] Falling back to the max-f1 cell — FLAGGING for manual review.")
    best = max(results, key=lambda r: r["f1"])
    best = dict(best)
    best["_flagged_low_precision"] = True
    return best


def print_table(results: list[dict], top_n: int = 12) -> None:
    print(f"\n[sweep] grid results (top {top_n} by f1, of {len(results)} cells)")
    print(f"  {'tau':<6} {'thresh':<7} {'prec':<6} {'rec':<6} {'f1':<6} "
          f"{'TP':<4} {'FP':<4} {'FN':<4} {'TN':<4}")
    for r in results[:top_n]:
        print(f"  {r['tau']:<6.2f} {r['threshold']:<7.2f} {r['precision']:<6.3f} "
              f"{r['recall']:<6.3f} {r['f1']:<6.3f} "
              f"{r['tp']:<4d} {r['fp']:<4d} {r['fn']:<4d} {r['tn']:<4d}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rebuild", action="store_true",
                    help="recompute judge scores + cosines even if sweep_cache.json exists "
                         "(uses API/embedding quota)")
    a = p.parse_args()

    matrix = build_matrix(rebuild=a.rebuild)
    results = sweep(matrix)
    print_table(results)

    winner = pick_winner(results)
    print("\n[sweep] WINNER")
    flag = " *** FLAGGED: precision < 0.90 ***" if winner.get("_flagged_low_precision") else ""
    print(f"  tau={winner['tau']:.2f} threshold={winner['threshold']:.2f}{flag}")
    print(f"  precision={winner['precision']:.3f} recall={winner['recall']:.3f} "
          f"f1={winner['f1']:.3f}")
    print(f"  confusion: TP={winner['tp']} FP={winner['fp']} "
          f"FN={winner['fn']} TN={winner['tn']}")
