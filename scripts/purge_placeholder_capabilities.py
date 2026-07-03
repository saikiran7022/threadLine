#!/usr/bin/env python3
"""purge_placeholder_capabilities.py — one-off/rerunnable maintenance script.

Drops residual heuristic/dry-run placeholder rows from
data/processed_capabilities.json: records whose `capability` text is
verbatim-identical to `source_title`, the signature left by
pipeline/extract.py::_heuristic_extract() (the offline --dry-run path,
which always emits `maturity: 2, confidence: 0.6` and sets
`capability = item['title'][:160]`).

A prior round already purged 187 rows of this class; this catches the 8
that remained (flagged by scripts/validate_data.py's "capability text
identical to source_title" WARN check).

Backs up data/processed_capabilities.json to
data/processed_capabilities.backup.json before writing the filtered result
back in place, preserving the existing
`json.dumps(..., indent=1, ensure_ascii=False)` formatting.

Usage:
    python3 scripts/purge_placeholder_capabilities.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROCESSED_PATH = DATA / "processed_capabilities.json"
BACKUP_PATH = DATA / "processed_capabilities.backup.json"


def _is_placeholder(rec: dict) -> bool:
    cap = (rec.get("capability") or "").strip()
    title = (rec.get("source_title") or "").strip()
    return bool(cap) and bool(title) and cap == title


def main() -> int:
    if not BACKUP_PATH.exists():
        shutil.copyfile(PROCESSED_PATH, BACKUP_PATH)
        print(f"Backed up {PROCESSED_PATH} -> {BACKUP_PATH}")
    else:
        print(f"Backup already exists at {BACKUP_PATH}, not overwriting")

    with PROCESSED_PATH.open(encoding="utf-8") as f:
        records = json.load(f)

    before = len(records)
    kept = [r for r in records if not _is_placeholder(r)]
    dropped = before - len(kept)

    with PROCESSED_PATH.open("w", encoding="utf-8") as f:
        f.write(json.dumps(kept, indent=1, ensure_ascii=False))

    print(f"data/processed_capabilities.json: {before} -> {len(kept)} records ({dropped} dropped)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
