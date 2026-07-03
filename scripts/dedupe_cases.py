#!/usr/bin/env python3
"""dedupe_cases.py — one-off/rerunnable maintenance script.

Removes near-duplicate case pairs from data/cases.json: pairs that describe
the identical real-world topic under two different ids/titles (differing
only in generation-wave provenance — older bulk-injection schema vs newer
mined/everyday-unlocks schema — and diverging content such as era/status/
score/blurb). Reproduce the full pair list with a normalized-title match:

    python3 -c "import json,re; c=json.load(open('data/cases.json')); \\
      seen={}; [print(seen[n],'|',x['id']) if (n:=re.sub(r'[^a-z0-9]+','',\\
      x.get('title','').lower())) in seen else seen.setdefault(n,x['id']) \\
      for x in c]"

For each pair below we keep the richer/more accurate record (favoring a
non-empty `unlocks` array, populated canonical fields, and factually more
current/correct content after inspecting both blurbs) and drop the other.
No data/signals.json, data/eval_pairs.json, or data/capabilities.json entry
references any of the dropped ids (verified before running this script).

Backs up data/cases.json to data/cases.backup.json before writing the
filtered result back in place, preserving the existing
`json.dumps(..., indent=1, ensure_ascii=False)` formatting.

Usage:
    python3 scripts/dedupe_cases.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES_PATH = DATA / "cases.json"
BACKUP_PATH = DATA / "cases.backup.json"

# id to drop -> id kept covering the same real-world topic (with a short
# reason for the record).
DROP_IDS = {
    # Both non-empty unlocks; "haps" is the richer hand-authored
    # everyday-unlocks-schema entry with a concrete, cited 2025 real-world
    # unlock (Amprius/Zephyr 67-day flight); the dropped record is generic
    # templated prose with an empty unlocks array.
    "high-altitude-platform-stations": "haps",
    # The kept record has a non-empty unlocks array and specific, internally
    # consistent facts (program cancelled 1993 after $1.7B spent); the
    # dropped record has an empty unlocks array and less detail.
    "national-aerospace-plane-naspx30": "national-aerospace-plane-nasp-x-30",
    # The kept record (era 2022-present, non-empty unlocks) matches
    # Highview Power's actual Carrington 50MW/300MWh buildout timeline; the
    # dropped record's "50MW pilot operating" by 2018 is not accurate
    # (Highview's 2018 pilot was 5MW).
    "liquid-air-energy-storage": "liquid-air-energy-storage-laes",
    # Both non-empty unlocks; the kept record's "2010s-present"/"stalled"
    # framing (DALI-concept rover-deployment autonomy blocker) better
    # matches the topic's actual multi-decade-and-ongoing status than the
    # dropped record's "2030s"/"watch" framing.
    "lunar-farside-radio-telescope": "lunar-far-side-radio-telescope",
    # Both non-empty unlocks; the kept record's why_stalled cites the real,
    # specific V2G standards (ISO 15118-20, IEEE 1547) more precisely than
    # the dropped record's IEEE 2030.5/state-PUC framing.
    "vehicle-to-grid-v2g-bidirectional-charge": "vehicle-to-grid-v2g-bi-directional-charg",
}


def main() -> int:
    if not BACKUP_PATH.exists():
        shutil.copyfile(CASES_PATH, BACKUP_PATH)
        print(f"Backed up {CASES_PATH} -> {BACKUP_PATH}")
    else:
        print(f"Backup already exists at {BACKUP_PATH}, not overwriting")

    with CASES_PATH.open(encoding="utf-8") as f:
        cases = json.load(f)

    before = len(cases)
    kept_ids = {c.get("id") for c in cases} - set(DROP_IDS)
    # Sanity: every id we intend to keep must actually exist.
    for drop_id, keep_id in DROP_IDS.items():
        if keep_id not in kept_ids:
            raise SystemExit(f"expected kept id {keep_id!r} not found in cases.json")

    kept = [c for c in cases if c.get("id") not in DROP_IDS]
    dropped = before - len(kept)

    with CASES_PATH.open("w", encoding="utf-8") as f:
        f.write(json.dumps(kept, indent=1, ensure_ascii=False))

    print(f"data/cases.json: {before} -> {len(kept)} records ({dropped} dropped)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
