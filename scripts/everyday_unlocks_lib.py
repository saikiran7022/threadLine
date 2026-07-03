#!/usr/bin/env python3
"""
everyday_unlocks_lib.py — shared helper + canonical sets for the
"everyday-life cross-domain unlock" case waves.

Each wave file (gen_everyday_unlocks_wN.py) imports C() from here and defines a
CASES list of rich case dicts. The merger (merge_everyday_unlocks.py --gen ...)
appends them to data/cases.json with backup + dedup.
"""
from __future__ import annotations

CANON_FIELDS = {
    "Energy", "Transport", "Aerospace", "Computing & AI",
    "Materials & Chem", "Manufacturing", "Consumer Tech", "Earth & Resources",
}
CANON_BLOCKERS = {
    "Energy density", "Compute cost", "Material limits",
    "Drilling & extraction cost", "Membrane / interface efficiency",
    "Regulation & public trust", "Manufacturing precision & scale",
    "Sensing & observability", "Autonomy & control", "Forecasting & uncertainty",
}
CANON_STATUS = {"revived", "motion", "watch", "stalled"}


def C(title, era, status, score, frm, unlocks, blockerType,
      blurb, then, blocker, unlock, now, impact, diff):
    """Construct a rich case dict (id assigned at merge time)."""
    assert frm in CANON_FIELDS, f"bad field {frm!r} in {title!r}"
    assert all(u in CANON_FIELDS for u in unlocks), f"bad unlocks {unlocks!r} in {title!r}"
    assert frm not in unlocks, f"case unlocks includes its own field {frm!r} in {title!r}"
    assert blockerType in CANON_BLOCKERS, f"bad blockerType {blockerType!r} in {title!r}"
    assert status in CANON_STATUS, f"bad status {status!r} in {title!r}"
    assert 0 <= score <= 100, f"bad score {score} in {title!r}"
    assert 2 <= len(impact) <= 4 and all(len(x) == 2 for x in impact), f"bad impact in {title!r}"
    assert 2 <= len(diff) <= 4 and all(len(x) == 3 for x in diff), f"bad diff in {title!r}"
    return {
        "title": title, "era": era, "status": status, "score": score,
        "from": frm, "unlocks": unlocks, "blockerType": blockerType,
        "blurb": blurb, "then": then, "blocker": blocker, "unlock": unlock,
        "now": now, "impact": impact, "diff": diff,
    }
