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


_SOURCE_FILES = (
    ROOT / "taxonomy.json",
    DATA / "processed_capabilities.json",
    DATA / "cases.json",
)


def _fingerprint():
    """Lightweight mtime+size fingerprint of the source files build_pool()
    derives the job pool from. Used to detect that another script in this
    multi-agent repo (merge_everyday_unlocks.py, seed_to_cases.py,
    gen_prog*.py, ...) mutated cases.json/taxonomy.json/processed_capabilities
    between two chunked invocations of this loop, so a stale persisted queue
    can be reconciled instead of crashing with a bare KeyError.
    """
    parts = []
    for p in _SOURCE_FILES:
        try:
            st = p.stat()
            parts.append(f"{p.name}:{st.st_size}:{int(st.st_mtime)}")
        except FileNotFoundError:
            parts.append(f"{p.name}:missing")
    return "|".join(parts)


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


def _init_state(pool, rounds, fingerprint):
    return {
        "rounds": rounds,
        "pool_size": len(pool),
        "round": 0,
        "queue": [["0", e["key"]] for e in pool],   # [round_tag, key]
        "results": {},     # key -> {scores, best, rationale, mechanism, meta...}
        "round_new": {},   # round -> count of newly validated
        "done": False,
        "fingerprint": fingerprint,
    }


def _reconcile_state(state, pool, fingerprint):
    """Called when the source-data fingerprint changed since the queue was
    persisted. Drops queue entries (and, defensively, result entries used
    only for in-flight bookkeeping) whose key no longer exists in the freshly
    rebuilt pool, so a stale key can never reach a bare `by_key[key]` lookup.
    Newly-appeared pool entries are NOT auto-enqueued here — that would
    silently grow the job outside the run the caller asked for; re-running
    with a fresh STATE (or deleting it) picks up new entries via _init_state.
    """
    by_key = {e["key"]: e for e in pool}
    before_n = len(state["queue"])
    new_queue = [[round_tag, key] for round_tag, key in state["queue"] if key in by_key]
    dropped = before_n - len(new_queue)
    if dropped:
        print(f"[recorrelate] source data changed since last chunk — "
              f"dropped {dropped} stale queue entr{'y' if dropped == 1 else 'ies'} "
              f"no longer present in taxonomy/cases/capabilities")
    state["queue"] = new_queue
    state["fingerprint"] = fingerprint
    return state


def _apply_cli_overrides(state, pool, args):
    """Honor --rounds/--pool changes passed on a *resumed* invocation instead
    of silently discarding them (they used to be consulted only the very
    first time STATE was created via _init_state()).

    * --rounds increase: raise state["rounds"] so the loop keeps going past
      the old limit; if the loop had already reached state["done"] purely
      because it hit the old round cap, re-queue any still-borderline pairs
      for one more refine round.
    * --pool increase: enqueue any newly-available pool entries (pairs that
      weren't in the pool at the old, smaller size) for round "0", mirroring
      how _init_state() seeds the initial round.
    * A decrease in either flag is NOT honored (shrinking queued/refined work
      silently could hide already-in-flight results) -- a clear warning is
      printed instead, telling the user to delete STATE to apply it.
    """
    # Backward compat: STATE files written before this field existed have no
    # pool_size recorded. Adopt the just-requested --pool as the baseline so
    # future changes are detected relative to *this* invocation.
    state.setdefault("pool_size", args.pool)

    old_rounds = state.get("rounds")
    if old_rounds is not None and args.rounds != old_rounds:
        if args.rounds > old_rounds:
            print(f"[recorrelate] --rounds increased ({old_rounds} -> {args.rounds}); "
                  f"honoring new value")
            state["rounds"] = args.rounds
            if state.get("done") and state["round"] < state["rounds"]:
                borderline = [k for k, v in state["results"].items()
                              if BORDERLINE_LO <= v["best"] < ACCEPT]
                if borderline:
                    state["round"] += 1
                    state["queue"] = [[str(state["round"]), k] for k in borderline]
                    state["done"] = False
        else:
            print(f"[recorrelate] WARNING: --rounds={args.rounds} is lower than "
                  f"the persisted STATE's rounds={old_rounds} -- ignoring; "
                  f"delete data/recorrelate_state.json to apply a lower value")

    old_pool_size = state["pool_size"]
    if args.pool != old_pool_size:
        if args.pool > old_pool_size:
            existing = {key for _, key in state["queue"]} | set(state["results"].keys())
            new_entries = [e for e in pool if e["key"] not in existing]
            if new_entries:
                print(f"[recorrelate] --pool increased ({old_pool_size} -> {args.pool}); "
                      f"enqueuing {len(new_entries)} newly-available pair(s)")
                state["queue"].extend([["0", e["key"]] for e in new_entries])
            state["pool_size"] = args.pool
        else:
            print(f"[recorrelate] WARNING: --pool={args.pool} is lower than "
                  f"the persisted STATE's pool_size={old_pool_size} -- ignoring; "
                  f"delete data/recorrelate_state.json to apply a lower value")

    return state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=10)
    ap.add_argument("--pool", type=int, default=100)
    ap.add_argument("--budget", type=float, default=38.0)
    args = ap.parse_args()

    pool, tax = build_pool(args.pool)
    by_key = {e["key"]: e for e in pool}
    fingerprint = _fingerprint()

    if STATE.exists():
        state = json.loads(STATE.read_text())
        if state.get("fingerprint") != fingerprint:
            state = _reconcile_state(state, pool, fingerprint)
        state = _apply_cli_overrides(state, pool, args)
    else:
        state = _init_state(pool, args.rounds, fingerprint)

    results = state["results"]
    t0 = time.time()
    did = 0
    skipped_stale = 0

    def judge_one(key, round_tag):
        e = by_key.get(key)
        if e is None:
            # Source data changed underneath us and this key fell out of the
            # pool between the fingerprint check above and here (e.g. a
            # concurrent writer). Skip rather than crash the whole chunk.
            return False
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
        return True

    # Drain the queue within the time budget.
    while state["queue"] and (time.time() - t0) < args.budget:
        round_tag, key = state["queue"].pop(0)
        if key not in by_key:
            print(f"[recorrelate] skipping stale queue key (source data changed): {key}")
            skipped_stale += 1
            continue
        before = results.get(key, {}).get("best", -1.0)
        if not judge_one(key, round_tag):
            skipped_stale += 1
            continue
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
    stale_note = f" | skipped_stale {skipped_stale}" if skipped_stale else ""
    print(f"chunk: +{did} judged this call | round {state['round']} | "
          f"judged_total {len(results)} | validated {validated} | "
          f"queue {remaining} | done {state['done']} | round_new {state['round_new']}"
          f"{stale_note}")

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
        e = by_key.get(key)
        if e is None:
            # Source data changed (e.g. the case/capability was edited or
            # removed) between when this key was judged and finalize time.
            print(f"[recorrelate] finalize: skipping validated key no longer "
                  f"in pool: {key}")
            continue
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
