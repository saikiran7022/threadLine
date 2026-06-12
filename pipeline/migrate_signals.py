"""One-shot migration: signals.json tuples -> object schema v1."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .signals import migrate_tuple_signal

ROOT = Path(__file__).resolve().parent.parent
SIGNALS = ROOT / "data" / "signals.json"


def migrate(data: list) -> list[dict]:
    out = []
    for row in data:
        if isinstance(row, dict):
            out.append(row)
        elif isinstance(row, (list, tuple)) and len(row) == 5:
            out.append(migrate_tuple_signal(list(row)))
        else:
            raise ValueError(f"Unrecognized signal row: {row!r}")
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="print count only")
    a = p.parse_args()
    raw = json.loads(SIGNALS.read_text())
    migrated = migrate(raw)
    if a.dry_run:
        print(f"Would migrate {len(migrated)} signals")
        return
    SIGNALS.write_text(json.dumps(migrated, indent=1))
    print(f"[migrate] wrote {len(migrated)} object signals -> {SIGNALS.name}")


if __name__ == "__main__":
    main()
