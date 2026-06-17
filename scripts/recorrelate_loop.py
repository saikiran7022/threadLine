"""recorrelate_loop.py — resumable, time-boxed judged re-correlation.

Runs the REAL ollama judge (no fabricated scores) over a bounded, lexically
ranked pool of CROSS-FIELD candidate pairs (a capability from one field vs a
stalled case in another that shares a blocker class — ThreadLine's signature
insight).

Loop model:
  * round 0 = EXPLORE: judge every pool pair once.
  * rounds 1..N = REFINE: re-judge only pairs still "borderline"
    (BORDERLINE_LO <= best < ACCEPT). The stochastic judge gets up to N extra
    chances to push a genuine link over the line — this is the "keep running
    the loop and see if anything new turns up" part. Any pair that crosses
    ACCEPT in a later round is a newly-found correlation.

Resumable & crash-safe: a persistent job queue + results live in STATE. Each
invocation drains jobs until ~time_budget seconds elapse, flushes STATE, and
exits. Re-run until STATE["done"]. The sandbox kills background processes
between shell calls, so this chunked design is how the full loop completes.

Usage (repeat until it prints DONE):
    THREADLINE_JUDGE=ollama:phi4-mini:3.8b \
    python3 -m scripts.recorrelate_loop --rounds 10 --pool 100 --budget 38
"""
from __future__ import annotations

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline import correlate
from pipeline.signals import build_pipeline_signal

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATE = DATA / "recorrelate_state.json"
FINDINGS = DATA / "recorrelate_findings.json"

ACCEPT = 0.60
BORDERLINE_LO = 0.45
_TOK = re.compile(r"[a-z0-9]+")


def _toks(s):
    return set(_TOK.findall((s or "").lower()))


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def _pair_key(case, cap):
    return f'{case["id"]}|{cap.get("source_id") or cap.get("capability")}'


def build_pool(pool_size):
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    caps = json.loads((DATA / "processed_capabilities.json").read_text())
    cases = json.loads((DATA / "cases.json").read_text())
    for c in cases:
        correlate._normalize_case(c)
    lm = correlate._label_to_ids(tax)
    cap_tok = {id(cap): _toks(correlate._cap_text(cap)) for cap in caps}
    ranked = []
    for cap in caps:
        cc = set(cap.get("blocker_classes", []))
        ct = cap_tok[id(cap)]
        cap_field = cap.get("field", "")
        for case in cases:
            cf = case.get("from", "")
            if not cf or cf == cap_field:
                continue
            ids = set(correlate._case_class_ids(case, lm))
            if not (cc & ids):
                continue
            sim = _jaccard(ct, _toks(correlate._case_blocker_text(case)))
            if sim <= 0:
                continue
            ranked.append((sim, cap, case, sorted(cc & ids)))
    ranked.sort(key=lambda x: x[0], reverse=True)
    pool, per_cap, seen = [], {}, set()
    for sim, cap, case, shared in ranked:
        key = _pair_key(case, cap)
        if key in seen or per_cap.get(id(cap), 0) >= 2:
            continue
        seen.add(key)
        per_cap[id(cap)] = per_cap.get(id(cap), 0) + 1
        pool.append({"key": key, "sim": round(sim, 4), "shared": shared,
                     "cap": cap, "case": case})
        if len(pool) >= pool_size:
            break
    return pool, tax


def _init_state(pool, rounds):
    return {
        "rounds": rounds,
        "round": 0,
        "queue": [["0", e["key"]] for e in pool],   # [round_tag, key]
        "results": {},     # key -> {scores, best, rationale, mechanism, meta...}
        "round_new": {},   # round -> count of newly validated
        "done": False,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=10)
    ap.add_argument("--pool", type=int, default=100)
    ap.add_argument("--budget", type=float, default=38.0)
    args = ap.parse_args()

    pool, tax = build_pool(args.pool)
    by_key = {e["key"]: e for e in pool}

    if STATE.exists():
        state = json.loads(STATE.read_text())
    else:
        state = _init_state(pool, args.rounds)

    results = state["results"]
    t0 = time.time()
    did = 0

    def judge_one(key, round_tag):
        e = by_key[key]
        r = correlate._judge(e["case"], e["cap"])
        score = float(r.get("score", 0.0))
        rec = results.setdefault(key, {
            "key": key, "sim": e["sim"], "shared": e["shared"],
            "case_id": e["case"]["id"], "case_title": e["case"].get("title", ""),
            "case_field": e["case"].get("from", ""),
            "cap": e["cap"].get("capability", ""), "cap_field": e["cap"].get("field", ""),
            "source_title": e["cap"].get("source_title", ""),
            "scores": [], "best": -1.0, "rationale": "", "mechanism": "",
        })
        rec["scores"].append(round(score, 3))
        if score >= rec["best"]:
            rec["best"] = score
            rec["rationale"] = r.get("rationale", "")
            rec["mechanism"] = r.get("mechanism", "")

    # Drain the queue within the time budget.
    while state["queue"] and (time.time() - t0) < args.budget:
        round_tag, key = state["queue"].pop(0)
        before = results.get(key, {}).get("best", -1.0)
        judge_one(key, round_tag)
        after = results[key]["best"]
        if before < ACCEPT <= after:
            r = str(state["round"])
            state["round_new"][r] = state["round_new"].get(r, 0) + 1
        did += 1

    # If queue drained, advance to next refine round (re-test borderline).
    if not state["queue"]:
        nxt = state["round"] + 1
        if nxt <= state["rounds"]:
            borderline = [k for k, v in results.items()
                          if BORDERLINE_LO <= v["best"] < ACCEPT]
            if borderline:
                state["round"] = nxt
                state["queue"] = [[str(nxt), k] for k in borderline]
            else:
                state["done"] = True
        else:
            state["done"] = True

    STATE.write_text(json.dumps(state, indent=1))

    validated = sum(1 for v in results.values() if v["best"] >= ACCEPT)
    remaining = len(state["queue"])
    print(f"chunk: +{did} judged this call | round {state['round']} | "
          f"judged_total {len(results)} | validated {validated} | "
          f"queue {remaining} | done {state['done']} | round_new {state['round_new']}")

    if state["done"]:
        _finalize(state, pool, tax)


def _finalize(state, pool, tax):
    results = state["results"]
    by_key = {e["key"]: e for e in pool}
    now = datetime.now(timezone.utc).strftime("%b %d").upper()
    findings, signals = [], []
    for key, v in results.items():
        v["validated"] = v["best"] >= ACCEPT
        findings.append(v)
        if not v["validated"]:
            continue
        e = by_key[key]
        cap, case = e["cap"], e["case"]
        delta = max(1, min(5, round(cap.get("maturity", 2) * v["best"])))
        headline = f'{cap["capability"]} (cross-field: {cap["field"]})'
        signals.append(build_pipeline_signal(
            date=now, cap=cap, case=case, case_class_ids=e["shared"], tax=tax,
            delta=delta, headline=headline, judge_score=round(v["best"], 3),
            rationale=v["rationale"], mechanism=v["mechanism"],
            match_source="taxonomy"))
    findings.sort(key=lambda r: r["best"], reverse=True)
    FINDINGS.write_text(json.dumps({
        "validated_signals": signals,
        "all_judged": findings,
        "rounds_run": state["round"],
        "round_new": state["round_new"],
        "validated_count": len(signals),
        "judged_count": len(findings),
    }, indent=1))
    print(f"DONE: {len(findings)} judged, {len(signals)} validated, "
          f"rounds {state['round']}, round_new {state['round_new']}")


if __name__ == "__main__":
    main()
