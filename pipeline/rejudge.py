"""
rejudge.py — backfill judge scores for pipeline signals that are missing them.

Reads data/signals.json, finds pipeline-provenance signals with null judge scores,
calls the judge LLM for each, and writes the updated scores back.

Usage:
    python -m pipeline.rejudge
    python -m pipeline.rejudge --limit 10   # process at most N signals
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SIGNALS = DATA / "signals.json"
CASES = DATA / "cases.json"

JUDGE_PROMPT = """Stalled project: {title}
Why it stalled: {blocker}

New capability (from {field}): {capability}
Source: {source_title}

On a scale 0.0-1.0, how directly could this capability help dissolve that
specific blocker? Consider technical fit, not hype. Reply with ONLY a number."""


def _parse_field_from_rationale(rationale: str) -> str:
    """Extract the field name from a build_rationale string.

    Format: "New work in {field} advances {labels} — overlapping the blocker for "{title}"."
    """
    m = re.search(r"^New work in (.+?) advances ", rationale)
    return m.group(1) if m else ""


def _judge_signal(case: dict, signal: dict) -> float:
    field = _parse_field_from_rationale(signal.get("rationale", ""))
    headline = signal.get("headline", "")
    # Strip cross-field suffix: "(cross-field: ...)"
    capability = re.sub(r"\s*\(cross-field:.+\)\s*$", "", headline).strip()
    sources = signal.get("sources", [])
    source_title = sources[0].get("title", "") if sources else ""

    txt = llm.ask_role(
        "judge",
        JUDGE_PROMPT.format(
            title=case["title"],
            blocker=case["blocker"],
            field=field,
            capability=capability,
            source_title=source_title,
        ),
        8,
    )
    try:
        return max(0.0, min(1.0, float(txt.strip())))
    except ValueError:
        raise ValueError(f"unparseable judge response: {txt!r}") from None


def run(limit: int | None = None) -> None:
    signals = json.loads(SIGNALS.read_text())
    cases = json.loads(CASES.read_text())
    cases_by_id = {c["id"]: c for c in cases}

    # Find pipeline signals missing judge scores
    to_judge = [
        (i, s)
        for i, s in enumerate(signals)
        if s.get("provenance") == "pipeline" and (s.get("scores") or {}).get("judge") is None
    ]

    if not to_judge:
        print("[rejudge] all pipeline signals already have judge scores — nothing to do")
        return

    print(f"[rejudge] found {len(to_judge)} pipeline signals without judge scores")
    if limit is not None and limit < len(to_judge):
        to_judge = to_judge[:limit]
        print(f"[rejudge] processing first {limit}")

    updated = 0
    for idx, sig in to_judge:
        case_id = sig.get("caseId")
        case = cases_by_id.get(case_id)
        if case is None:
            print(f"  [SKIP] signal {idx}: unknown caseId {case_id!r}")
            continue

        try:
            score = _judge_signal(case, sig)
        except Exception as exc:
            # Transient failure (network error, rate limit, unparseable reply, etc.)
            # Leave scores['judge'] as None so a future rejudge run retries this
            # signal instead of permanently baking in a false 0.0 verdict.
            print(f"  [FAIL-RETRY] signal {idx} ({sig['caseId']}): {exc}")
            continue

        if sig.get("scores") is None:
            sig["scores"] = {}
        sig["scores"]["judge"] = score
        updated += 1
        print(f"  [{updated}/{len(to_judge)}] {sig['caseId']:>4} score={score:.2f}  "
              f"\"{sig.get('headline','')[:80]}\"")

        # Flush after every update for crash-safety
        SIGNALS.write_text(json.dumps(signals, indent=1, ensure_ascii=False))

    print(f"[rejudge] done — updated {updated} signals")
    print(f"[rejudge] signals file written to {SIGNALS}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int, default=None, metavar="N")
    a = p.parse_args()
    run(a.limit)
