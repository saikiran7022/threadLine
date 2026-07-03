#!/usr/bin/env python3
"""fix_truncated_ids.py — one-off repair for the slugify() trailing-hyphen
truncation bug (see scripts/_id_utils.py history + CLAUDE.md round-5 notes).

scripts/_id_utils.py's old `slugify()` did `slug[:maxlen]` with no re-strip
after the cut, so whenever the 40-char boundary landed right after a hyphen
the emitted id ended in a trailing '-'. This left 341 malformed ids in
data/cases.json (e.g. 'ceramic-matrix-composite-turbine-blades-').

This script is a one-off, run-once repair for the already-generated data:
    - _id_utils.py itself is fixed separately so future runs don't
      reintroduce the bug.
    - This script cleans up the *existing* 341 bad ids in data/cases.json.

For every case id ending in '-':
    new_id = id.rstrip('-')
    if new_id not already used by another case:
        rename to new_id
    else (confirmed 7 real collisions -- see CLAUDE.md round-5 notes):
        fall back to _id_utils.unique_suffix() to append a numeric suffix
        rather than silently overwriting/colliding with the existing case.

Verified via full-corpus grep that no other data file (signals.json,
capabilities.json, eval_pairs.json, case_candidates.json) references any of
the 341 truncated ids by string, so this is a same-file, no-cross-reference-
update-needed rename.

Read-modify-write with a timestamped backup, mirroring the pattern used by
prior rounds' merge scripts (see scripts/merge_suffix_collision_dupes_r4.py).

Usage:
    python3 scripts/fix_truncated_ids.py
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _id_utils import unique_suffix  # noqa: E402

CASES_PATH = ROOT / "data" / "cases.json"


def main() -> int:
    with CASES_PATH.open(encoding="utf-8") as f:
        cases = json.load(f)

    used_ids = {c.get("id") for c in cases if c.get("id")}

    renamed = []
    collisions = []

    for c in cases:
        cid = c.get("id")
        if not cid or not cid.endswith("-"):
            continue
        new_id = cid.rstrip("-")
        if new_id not in used_ids:
            # Simple rename: free the old id, claim the new one.
            used_ids.discard(cid)
            used_ids.add(new_id)
            c["id"] = new_id
            renamed.append((cid, new_id))
        else:
            # Real collision with an existing, different case: don't
            # overwrite it. Coin a numeric-suffixed id instead.
            used_ids.discard(cid)
            candidate = unique_suffix(new_id, used_ids, maxlen=40)
            used_ids.add(candidate)
            c["id"] = candidate
            collisions.append((cid, candidate))

    total = len(renamed) + len(collisions)
    if total == 0:
        print("No truncated ids found -- nothing to do.")
        return 0

    # Backup before writing. Naming matches the existing gitignored
    # convention used by prior one-off maintenance scripts (see .gitignore:
    # "data/cases.backup.*.json" -- dedupe_cases.py, purge_*.py,
    # merge_suffix_collision_dupes_r4.py) so the backup isn't accidentally
    # committed.
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = CASES_PATH.parent / f"cases.backup.{ts}.json"
    shutil.copyfile(CASES_PATH, backup_path)
    print(f"Backed up {CASES_PATH} -> {backup_path}")

    with CASES_PATH.open("w", encoding="utf-8") as f:
        # Mirrors the existing on-disk formatting convention (see
        # scripts/dedupe_cases.py / merge_suffix_collision_dupes_r4.py):
        # json.dumps(..., indent=1, ensure_ascii=False).
        f.write(json.dumps(cases, indent=1, ensure_ascii=False))

    print(f"Renamed {len(renamed)} truncated ids directly (no collision).")
    print(f"Resolved {len(collisions)} truncated ids via numeric suffix (real collisions):")
    for old, new in collisions:
        print(f"    {old!r} -> {new!r}")

    # Sanity check: no duplicate ids remain, none end in '-'.
    ids = [c.get("id") for c in cases]
    assert len(ids) == len(set(ids)), "duplicate ids introduced by repair!"
    assert not any((cid or "").endswith("-") for cid in ids), "trailing-hyphen ids remain!"
    print(f"Post-repair sanity check passed: {len(ids)} ids, all unique, none trailing '-'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
