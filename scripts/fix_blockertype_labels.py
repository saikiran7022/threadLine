#!/usr/bin/env python3
"""fix_blockertype_labels.py — one-off canonicalization of blockerType label
drift in data/cases.json (see CLAUDE.md round-5 notes).

taxonomy.json is the canonical source for blocker labels, but data/cases.json
contained 4 distinct non-canonical blockerType strings covering 2,012 cases:

    'Manufacturing precision'   -> 'Manufacturing precision & scale'
    'Regulation & trust'        -> 'Regulation & public trust'
    'Forecasting uncertainty'   -> 'Forecasting & uncertainty'
    'Extraction cost'           -> 'Drilling & extraction cost'

These currently resolve correctly at runtime only because
pipeline/correlate.py's _label_to_ids()/_norm() normalizes both the
canonical label AND the normalized blocker-class id into the same lookup
bucket -- i.e. the drift was silently papered over by a coincidental
id/label match, not a designed alias table. This script does a straight
string substitution keyed on blockerType (no other fields touched) so
data/cases.json matches taxonomy.json's blocker_classes[*].label exactly.

Read-modify-write with a timestamped backup, mirroring the pattern used by
prior rounds' merge scripts (see scripts/merge_suffix_collision_dupes_r4.py).

Usage:
    python3 scripts/fix_blockertype_labels.py
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = ROOT / "data" / "cases.json"
TAXONOMY_PATH = ROOT / "taxonomy.json"

# variant blockerType text -> canonical taxonomy.json label
VARIANT_TO_CANONICAL = {
    "Manufacturing precision": "Manufacturing precision & scale",
    "Regulation & trust": "Regulation & public trust",
    "Forecasting uncertainty": "Forecasting & uncertainty",
    "Extraction cost": "Drilling & extraction cost",
}


def main() -> int:
    with TAXONOMY_PATH.open(encoding="utf-8") as f:
        tax = json.load(f)
    canonical_labels = {meta["label"] for meta in tax["blocker_classes"].values()}
    for variant, canonical in VARIANT_TO_CANONICAL.items():
        assert canonical in canonical_labels, (
            f"{canonical!r} not found in taxonomy.json blocker_classes labels -- "
            "refusing to rewrite to a non-canonical value"
        )

    with CASES_PATH.open(encoding="utf-8") as f:
        cases = json.load(f)

    counts: dict[str, int] = {v: 0 for v in VARIANT_TO_CANONICAL}
    for c in cases:
        bt = c.get("blockerType")
        if bt in VARIANT_TO_CANONICAL:
            counts[bt] += 1
            c["blockerType"] = VARIANT_TO_CANONICAL[bt]

    total = sum(counts.values())
    if total == 0:
        print("No variant blockerType strings found -- nothing to do.")
        return 0

    # Naming matches the existing gitignored convention used by prior
    # one-off maintenance scripts (see .gitignore: "data/cases.backup.*.json"
    # -- dedupe_cases.py, purge_*.py, merge_suffix_collision_dupes_r4.py) so
    # the backup isn't accidentally committed.
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = CASES_PATH.parent / f"cases.backup.{ts}.json"
    shutil.copyfile(CASES_PATH, backup_path)
    print(f"Backed up {CASES_PATH} -> {backup_path}")

    with CASES_PATH.open("w", encoding="utf-8") as f:
        # Mirrors the existing on-disk formatting convention (see
        # scripts/dedupe_cases.py / merge_suffix_collision_dupes_r4.py):
        # json.dumps(..., indent=1, ensure_ascii=False).
        f.write(json.dumps(cases, indent=1, ensure_ascii=False))

    print(f"Rewrote {total} blockerType values to canonical taxonomy labels:")
    for variant, n in counts.items():
        if n:
            print(f"    {variant!r} -> {VARIANT_TO_CANONICAL[variant]!r} ({n} cases)")

    # Sanity check: no variant strings remain.
    remaining = [c.get("blockerType") for c in cases if c.get("blockerType") in VARIANT_TO_CANONICAL]
    assert not remaining, f"variant blockerType strings remain after rewrite: {remaining[:5]}"
    print("Post-repair sanity check passed: no variant blockerType strings remain.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
