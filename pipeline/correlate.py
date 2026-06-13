"""
correlate.py — Stage 3+4: match capabilities to stalled-project blockers,
emit signals, and update revival scores.

Matching logic (v0):
  - Each case carries blockerType (label); taxonomy maps labels <-> ids.
  - A capability matches a case when their blocker classes intersect.
  - Same-field AND cross-field matches both count; cross-field matches are
    flagged (they're ThreadLine's signature insight).
  - delta = round(maturity * confidence), capped at +5 per signal.
  - Optional --judge re-scores each match 0-1 with claude-sonnet-4-6
    before accepting (uses ANTHROPIC_API_KEY SDK or `claude` CLI — see pipeline/llm.py).

Usage:
    python -m pipeline.correlate            # heuristic accept
    python -m pipeline.correlate --judge    # LLM-judged relevance
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from . import llm
from .signals import build_pipeline_signal

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CAPS_IN = DATA / "extracted_capabilities.json"
CASES = DATA / "cases.json"
SIGNALS = DATA / "signals.json"
PROCESSED = DATA / "processed_capabilities.json"

JUDGE_MODEL = "claude-sonnet-4-6"
JUDGE_PROMPT = """Stalled project: {title}
Why it stalled: {blocker}

New capability (from {field}): {capability}
Source: {source_title}

On a scale 0.0-1.0, how directly could this capability help dissolve that
specific blocker? Consider technical fit, not hype. Reply with ONLY a number."""


def _label_to_ids(tax: dict) -> dict[str, list[str]]:
    """case blockerType label -> taxonomy ids (a label may map to one id)."""
    m: dict[str, list[str]] = {}
    for bid, meta in tax["blocker_classes"].items():
        m.setdefault(meta["label"], []).append(bid)
    return m


def _judge(case: dict, cap: dict) -> float:
    txt = llm.ask_role("judge", JUDGE_PROMPT.format(
        title=case["title"], blocker=case["blocker"],
        field=cap["field"], capability=cap["capability"],
        source_title=cap.get("source_title", "")), 8)
    try:
        return max(0.0, min(1.0, float(txt)))
    except ValueError:
        return 0.0


def run(use_judge: bool, accept_threshold: float = 0.5) -> None:
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    caps = json.loads(CAPS_IN.read_text()) if CAPS_IN.exists() else []
    cases = json.loads(CASES.read_text())
    signals = json.loads(SIGNALS.read_text()) if SIGNALS.exists() else []
    processed = json.loads(PROCESSED.read_text()) if PROCESSED.exists() else []
    label_map = _label_to_ids(tax)

    if use_judge:
        print(f"[correlate] judge backend: {llm.backend()}")

    now = datetime.now(timezone.utc).strftime("%b %d").upper()
    new_signals = 0

    for cap in caps:
        cap_classes = set(cap.get("blocker_classes", []))
        for case in cases:
            case_ids = set(label_map.get(case["blockerType"], []))
            if not (cap_classes & case_ids):
                continue

            relevance = cap.get("confidence", 0.5)
            if use_judge:
                relevance = _judge(case, cap)
            if relevance < accept_threshold:
                continue

            delta = max(1, min(5, round(cap.get("maturity", 2) * relevance)))
            cross = cap["field"] != case["from"]
            headline = (f"{cap['capability']}"
                        f"{' (cross-field: ' + cap['field'] + ')' if cross else ''}")
            judge_score = relevance if use_judge else None
            signals.append(build_pipeline_signal(
                date=now,
                cap=cap,
                case=case,
                case_class_ids=list(case_ids),
                tax=tax,
                delta=delta,
                headline=headline,
                judge_score=judge_score,
            ))
            case["score"] = min(100, case.get("score", 50) + delta)
            new_signals += 1
            tag = "CROSS" if cross else "same "
            print(f"[correlate] [{tag}] {cap['field']:>17} -> {case['title']}: +{delta}")

        processed.append(cap)

    CASES.write_text(json.dumps(cases, indent=1))
    SIGNALS.write_text(json.dumps(signals, indent=1))
    PROCESSED.write_text(json.dumps(processed, indent=1))
    CAPS_IN.write_text(json.dumps([], indent=1))
    print(f"[correlate] emitted {new_signals} signals; scores updated; "
          f"{len(processed)} capabilities archived")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--judge", action="store_true", help="LLM relevance judging before accept")
    p.add_argument("--threshold", type=float, default=0.5)
    a = p.parse_args()
    run(a.judge, a.threshold)
