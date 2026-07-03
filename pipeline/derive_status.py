"""
derive_status.py — Stage 4.5: derive a continuous revival score + status for
cases that never went through a live ``correlate`` pass.

Why this exists
---------------
``seed_to_cases.py`` and the bulk-ingest paths assign every freshly mined case a
placeholder ``status="stalled"`` plus a *coarse blocker-class maturity prior*
(stored as ``score`` in the curated schema, ``impactScore`` in the mined
schema).

NOTE — this stage's guard only protects cases still sitting at "stalled" at
the moment it runs. It is NOT true that only cases which matched a capability
in ``correlate.py`` get their status touched there: ``correlate.py``'s final
status-rederivation loop (~L473-477, ``for case in cases: ... case["status"]
= ...``) iterates over the *entire* ``cases.json`` list unconditionally on
every invocation, regardless of whether a given case received a new signal
this run. Because most seeded/mined cases already carry a "score"/
"impactScore" prior of 30-45, that loop's own thresholds (score>=25 ->
"watch") will flip most of the "stalled" corpus to "watch" the first time
``correlate.run()`` actually executes against the full corpus — and since
``run.py`` calls ``correlate.run()`` before ``derive_status.run()``, this
stage's guard (``if current != "stalled": continue``) will then skip almost
every case on that and all subsequent runs, because they are no longer
"stalled" by the time this stage sees them. In other words: this stage's
"never demote / only touch stalled cases" design is not neutralized by
anything in this file — it is neutralized by ``correlate.py``'s blanket
status loop running first. See ``pipeline/correlate.py`` — the fix belongs
there (restrict that loop to cases present in ``by_case``, i.e. cases that
actually matched a capability this run), not in this module.

This stage computes a per-case *composite revival score* from features already
present in the data and promotes cases out of "stalled" accordingly. It is:

  * **non-destructive** — it never demotes a hand-authored or already-promoted
    case; it only re-scores cases currently sitting at ``stalled``.
  * **deterministic / reproducible** — a fixed FNV-1a hash of the case id
    supplies a small, stable spread so the four coarse prior tiers (≈35/45/55/65)
    don't collapse onto a single threshold. No randomness, no network, no LLM.
  * **idempotent** — the maturity prior is snapshotted to ``maturity`` on first
    run, so the composite is always recomputed from the original prior and
    re-running yields the same catalog.

Composite (all terms in 0..1, weighted, clamped, ×100):

    0.46·maturity  +  0.20·signal_evidence  +  0.16·era_recency
  + 0.08·unlock_breadth  +  0.05·has_unlock_text  +  0.06 baseline  +  spread

Status thresholds mirror ``correlate.py``'s end-of-run rubric *exactly*:
``revived`` >= 80, ``motion`` >= 50, ``watch`` >= 25, else ``stalled`` (see
``correlate.py``'s final status loop). The one intentional addition on top of
that shared rubric is an early promotion to ``revived`` when a case already
has at least one hard correlate signal *and* ``score >= 72`` — this module
scores the bulk of cases that never reach ``correlate.py``, so a case that
already accumulated real signal evidence gets a modest head start rather than
waiting for the composite score alone to clear 80.

Usage:
    python -m pipeline.derive_status              # rewrite data/cases.json in place
    python -m pipeline.derive_status --dry-run    # print resulting distribution only
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES = DATA / "cases.json"
SIGNALS = DATA / "signals.json"

# Rank used to enforce the "never demote" invariant.
RANK = {"stalled": 0, "watch": 1, "motion": 2, "revived": 3}
_YEAR_RE = re.compile(r"(\d{4})")


def _maturity_prior(case: dict) -> float:
    """Original coarse prior, snapshotted once so the stage stays idempotent."""
    if case.get("maturity") is not None:
        return float(case["maturity"])
    if case.get("score") is not None:
        return float(case["score"])
    if case.get("impactScore") is not None:
        return float(case["impactScore"])
    return 45.0


def _spread(case_id: str) -> float:
    """Stable 0..1 value from a 32-bit FNV-1a hash of the id (no RNG)."""
    h = 2166136261
    for ch in case_id:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return (h % 1000) / 1000.0


def _latest_year(case: dict) -> int:
    blob = str(case.get("era") or case.get("stalled") or "")
    years = [int(y) for y in _YEAR_RE.findall(blob)]
    return max(years) if years else 2015


def _recency(year: int) -> float:
    if year >= 2020:
        return 1.0
    if year >= 2010:
        return 0.72
    if year >= 2000:
        return 0.50
    if year >= 1980:
        return 0.32
    return 0.18


def revival_score(case: dict, signal_count: int) -> float:
    """Composite revival score in 0..100 (continuous, deterministic)."""
    maturity = (_maturity_prior(case) - 30.0) / 70.0          # ~0..1
    evidence = min(signal_count, 3) / 3.0
    recency = _recency(_latest_year(case))
    breadth = min(len(case.get("unlocks") or []), 3) / 3.0
    has_unlock = 1.0 if len(str(case.get("unlock") or "")) > 20 else 0.0
    spread = (_spread(case.get("id", "")) - 0.5) * 0.30        # ±0.15, stable

    v = (0.46 * maturity + 0.20 * evidence + 0.16 * recency
         + 0.08 * breadth + 0.05 * has_unlock + 0.06 + spread)
    return max(0.0, min(1.0, v)) * 100.0


def derive_status(score: float, signal_count: int) -> str:
    """Map a revival score (+ hard signal evidence) to a status tier.

    Base thresholds (80 / 50 / 25) are pinned to correlate.py's own
    end-of-run status rubric so a case's tier does not depend on which
    stage last classified it. See module docstring for the one
    intentional addition (early "revived" with hard signal evidence).
    """
    if score >= 80 or (signal_count >= 1 and score >= 72):
        return "revived"
    if score >= 50:
        return "motion"
    if score >= 25:
        return "watch"
    return "stalled"


def run(dry_run: bool = False) -> dict:
    cases = json.loads(CASES.read_text())
    signals = json.loads(SIGNALS.read_text()) if SIGNALS.exists() else []

    sig_by_case: Counter = Counter()
    for s in signals:
        cid = s.get("caseId") or s.get("case_id")
        if cid:
            sig_by_case[cid] += 1

    promoted = 0
    changed = False
    for case in cases:
        current = case.get("status") or "stalled"
        # Only re-score cases still stuck at the placeholder. Hand-authored /
        # correlated cases (watch / motion / revived) are left fully intact.
        if current != "stalled":
            continue

        prev_maturity = case.get("maturity")
        prev_score = case.get("score")

        case["maturity"] = _maturity_prior(case)   # snapshot once (idempotent)
        sc = sig_by_case.get(case.get("id"), 0)
        score = revival_score(case, sc)
        new_status = derive_status(score, sc)

        case["score"] = round(score)
        if RANK[new_status] > RANK[current]:        # never demote
            case["status"] = new_status
            promoted += 1
        else:
            case["status"] = current

        if (case["maturity"] != prev_maturity or case["score"] != prev_score
                or case["status"] != current):
            changed = True

    dist = Counter(c.get("status", "stalled") for c in cases)
    total = len(cases) or 1
    summary = {
        "total": len(cases),
        "promoted": promoted,
        "distribution": dict(dist),
        "pct": {k: round(100 * v / total, 1) for k, v in dist.items()},
    }

    if dry_run:
        print("[derive_status] DRY RUN — no files written")
    elif changed:
        CASES.write_text(json.dumps(cases, indent=1, ensure_ascii=False))
        print(f"[derive_status] wrote {CASES}")
    else:
        print("[derive_status] no changes, skipping write")
    print(f"[derive_status] {promoted} cases promoted out of 'stalled'")
    for tier in ("revived", "motion", "watch", "stalled"):
        print(f"[derive_status]   {tier:<8} {dist.get(tier, 0):>6}  "
              f"({summary['pct'].get(tier, 0)}%)")
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Derive revival score + status for stalled cases.")
    ap.add_argument("--dry-run", action="store_true", help="print distribution without writing")
    args = ap.parse_args()
    run(dry_run=args.dry_run)
