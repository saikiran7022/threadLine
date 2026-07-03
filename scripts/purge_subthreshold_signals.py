#!/usr/bin/env python3
"""purge_subthreshold_signals.py — one-off/rerunnable maintenance script.

Drops "pipeline"-provenance signals from data/signals.json whose
scores.judge is strictly below pipeline/correlate.py's own accept_threshold
(0.4 — see `if relevance < accept_threshold: continue` in correlate.py).

These signals trace back to a `--dry-run`/heuristic capability extraction
that was later real-judge-scored by pipeline/rejudge.py (see commit a04b672
"backfill judge scores...") but never pruned once the backfilled score
revealed they fail the live accept-threshold gate a real correlate.py run
would enforce.

Backs up data/signals.json to data/signals.backup2.json (data/signals.backup.json
already exists / is reserved) before writing the filtered result back in
place, preserving the existing `json.dumps(..., indent=1, ensure_ascii=False)`
formatting.

Usage:
    python3 scripts/purge_subthreshold_signals.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SIGNALS_PATH = DATA / "signals.json"
BACKUP_PATH = DATA / "signals.backup2.json"

ACCEPT_THRESHOLD = 0.4


def _is_subthreshold(rec: dict) -> bool:
    if rec.get("provenance") != "pipeline":
        return False
    judge = (rec.get("scores") or {}).get("judge")
    return judge is not None and judge < ACCEPT_THRESHOLD


def main() -> int:
    if not BACKUP_PATH.exists():
        shutil.copyfile(SIGNALS_PATH, BACKUP_PATH)
        print(f"Backed up {SIGNALS_PATH} -> {BACKUP_PATH}")
    else:
        print(f"Backup already exists at {BACKUP_PATH}, not overwriting")

    with SIGNALS_PATH.open(encoding="utf-8") as f:
        signals = json.load(f)

    before = len(signals)
    kept = [s for s in signals if not _is_subthreshold(s)]
    dropped = before - len(kept)

    with SIGNALS_PATH.open("w", encoding="utf-8") as f:
        f.write(json.dumps(kept, indent=1, ensure_ascii=False))

    print(f"data/signals.json: {before} -> {len(kept)} records ({dropped} dropped)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
