#!/usr/bin/env python3
"""merge_suffix_collision_dupes_r4.py — one-off/rerunnable maintenance script.

Round-4 duplicate merge. Found via the id-suffix collision pattern (a case
id matching `^(.+)-(\\d+)$` whose base — the part before the trailing
`-N` — is *also* a case id): scripts/_id_utils.py's `unique_suffix()` (used
by seed_to_cases.py / gen_prog*.py / merge_everyday_unlocks.py whenever two
different name strings slugify to the same base) silently coined a `-N` id
instead of the generator's own name-based dedup catching the collision.

Reproduce the full candidate list:

    python3 -c "import json,re; cases=json.load(open('data/cases.json')); \\
      ids={c['id'] for c in cases}; pat=re.compile(r'^(.*)-(\\d+)$'); \\
      print([(m.group(1),c) for c in ids if (m:=pat.match(c)) \\
      and m.group(1) in ids])"

That query currently returns 4 candidates. Two are genuinely distinct cases
and must NOT be merged (verified by reading full record content):
  - direct-air-capture-at (Gigatonne Scale, Climeworks Orca, 2015-2023) vs
    direct-air-capture-at-2 (Solid Sorbents Pre-2018, 2008-2018) --
    different technology and era.
  - quantum-error-correction-surface-code (2022-present, IBM/Google) vs
    quantum-error-correction-surface-code-50 (50Q variant, 2020s) --
    different milestone.

The other two ARE confirmed true duplicates (both describe the identical
real-world topic in near-identical prose):
  - desertec (title "DESERTEC (Sahara-to-Europe Solar)", status watch,
    score 47, has a rich `unlock` field with a live citation link to the
    EU ELMED interconnector) and desertec-2 (title "DESERTEC", status
    motion, score 50) both describe the identical real DESERTEC consortium
    collapse (Dii GmbH 2014, cross-Mediterranean HVDC transmission
    politics, post-Arab-Spring re-prioritization).
  - thorium-molten-salt-reactor (title "...MSRE follow-on", era 1970-2010)
    and thorium-molten-salt-reactor-2 (title "...MSRE Follow-on at ORNL",
    era 1965-1976) both describe the identical ORNL Molten Salt Reactor
    Experiment.

For each pair we keep the richer/more specific record and drop the other.
Verified before running this script: data/signals.json and
data/capabilities.json have no references to any of the 4 candidate ids;
data/eval_pairs.json already references `desertec` (the surviving id), so
no repoint is needed anywhere.

Backs up data/cases.json to a timestamped data/cases.backup.<stamp>.json
before writing the filtered result back in place (a previous round already
left a non-timestamped data/cases.backup.json in place, so this script uses
its own timestamped filename rather than overwriting/skipping via that
name), preserving the existing `json.dumps(..., indent=1,
ensure_ascii=False)` formatting.

Usage:
    python3 scripts/merge_suffix_collision_dupes_r4.py
"""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES_PATH = DATA / "cases.json"

# id to drop -> id kept covering the same real-world topic.
DROP_IDS = {
    "desertec-2": "desertec",
    "thorium-molten-salt-reactor-2": "thorium-molten-salt-reactor",
}


def main() -> int:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = DATA / f"cases.backup.{stamp}.json"
    shutil.copyfile(CASES_PATH, backup_path)
    print(f"Backed up {CASES_PATH} -> {backup_path}")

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
