"""
build_site.py — Stage 5: publish data/*.json into the static site bundle.

Historically the whole dataset was inlined into a single site/data.js, which
grew past 20 MB at 11k cases and dominated first paint. The build now splits
the payload:

  site/data.js        — slim bundle loaded synchronously: meta (with
                        precomputed totals + field-pair bridge aggregates),
                        fields, signals, caps, and a highlight subset of
                        cases (signal-referenced + bridge top cases + top
                        scorers). Everything above the case browser renders
                        from this alone.
  site/data-cases.js  — the full cases array (window.THREADLINE_CASES_FULL),
                        lazy-loaded by the frontend on search/filter/deep-link
                        or archive browsing.

Old frontends that only know data.js keep working: cases in the slim bundle
use the exact same schema as before.

Usage:
    python -m pipeline.build_site
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE = ROOT / "site"

# Highlight-subset knobs. TOP_OVERALL keeps the best-scoring cases browsable
# before the full dataset arrives; PER_PAIR keeps the globe's side panel
# ("strongest cases" per bridge) fully clickable from the slim bundle.
TOP_OVERALL = 250
PER_PAIR = 8

STATUSES = ("revived", "motion", "watch", "stalled")


def _norm(case: dict) -> tuple[str, list, float, str]:
    """Mirror the site's normalizeCase(): (from, unlocks, score, status)."""
    from_field = case.get("from") or case.get("field") or ""
    unlocks = [u for u in (case.get("unlocks") or []) if u]
    score = case.get("score")
    if score is None:
        score = case.get("impactScore") or 0
    status = case.get("status") or "stalled"
    return from_field, unlocks, score, status


def _aggregate(cases: list[dict], fields: list[str]) -> tuple[dict, list[dict]]:
    """Precompute the totals + field-pair bridges the frontend used to derive
    from the full case array."""
    known = set(fields)
    status_counts = {s: 0 for s in STATUSES}
    bridge_count = 0
    score_sum = 0.0
    pairs: dict[tuple[str, str], dict] = {}

    for c in cases:
        from_field, unlocks, score, status = _norm(c)
        status_counts[status] = status_counts.get(status, 0) + 1
        bridge_count += len(unlocks)
        score_sum += score
        if not from_field or from_field not in known:
            continue
        for to in unlocks:
            if not to or to == from_field or to not in known:
                continue
            p = pairs.setdefault((from_field, to), {
                "from": from_field, "to": to, "count": 0,
                "status": {s: 0 for s in STATUSES}, "_top": [],
            })
            p["count"] += 1
            if status in p["status"]:
                p["status"][status] += 1
            p["_top"].append((score, c.get("id")))

    pair_list = []
    for p in pairs.values():
        top = sorted(p.pop("_top"), key=lambda t: -(t[0] or 0))[:PER_PAIR]
        p["ids"] = [cid for _, cid in top if cid]
        pair_list.append(p)
    pair_list.sort(key=lambda p: -p["count"])

    totals = {
        "cases": len(cases),
        "bridges": bridge_count,
        "fields": len(fields),
        "avg_score": round(score_sum / len(cases)) if cases else 0,
        "status": status_counts,
    }
    return totals, pair_list


def _highlight_ids(cases: list[dict], signals: list[dict], pair_list: list[dict]) -> set:
    keep = set()
    for s in signals:
        cid = s.get("caseId") or s.get("case_id")
        if cid:
            keep.add(cid)
    for p in pair_list:
        keep.update(p["ids"])
    by_score = sorted(cases, key=lambda c: -(_norm(c)[2] or 0))
    for c in by_score[:TOP_OVERALL]:
        if c.get("id"):
            keep.add(c["id"])
    return keep


def _dump_js(path: Path, var: str, payload) -> None:
    path.write_text(
        f"window.{var} = "
        + json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        + ";\n",
        encoding="utf-8",
    )


def run() -> None:
    fields = json.loads((DATA / "fields.json").read_text())
    cases = json.loads((DATA / "cases.json").read_text())
    signals = json.loads((DATA / "signals.json").read_text())
    caps = json.loads((DATA / "capabilities.json").read_text())
    briefs = json.loads((SITE / "data" / "problem-briefs.json").read_text(encoding="utf-8"))

    totals, pair_list = _aggregate(cases, fields)
    totals["signals"] = len(signals)
    keep = _highlight_ids(cases, signals, pair_list)
    keep.update(cid for brief in briefs for cid in brief["caseIds"])
    keep.update(cid for rows in caps.values() for _, _, ids in rows for cid in ids)
    slim_cases = [c for c in cases if c.get("id") in keep]

    payload = {
        "meta": {
            "schema_version": 2,
            "totals": totals,
            "pairs": pair_list,
            "cases_included": len(slim_cases),
            "full_data": "data-cases.js",
        },
        "fields": fields,
        "briefs": briefs,
        "cases": slim_cases,
        "signals": signals,
        "caps": caps,
        "generated": datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z",
    }

    out = SITE / "data.js"
    _dump_js(out, "THREADLINE_DATA", payload)
    full_out = SITE / "data-cases.js"
    _dump_js(full_out, "THREADLINE_CASES_FULL", cases)

    print(f"[build] wrote {out} ({out.stat().st_size:,} bytes, "
          f"{len(slim_cases)} highlight cases, {len(signals)} signals, "
          f"{len(pair_list)} bridges)")
    print(f"[build] wrote {full_out} ({full_out.stat().st_size:,} bytes, "
          f"{len(cases)} cases total)")


if __name__ == "__main__":
    run()
