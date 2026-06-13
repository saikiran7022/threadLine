"""
build_site.py — Stage 5: publish data/*.json into site/data.js.

The frontend keeps its inline data as a fallback, but if data.js is present
it takes precedence — so the pipeline's output drives the live site.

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


def run() -> None:
    payload = {
        "meta": {"schema_version": 1},
        "fields": json.loads((DATA / "fields.json").read_text()),
        "cases": json.loads((DATA / "cases.json").read_text()),
        "signals": json.loads((DATA / "signals.json").read_text()),
        "caps": json.loads((DATA / "capabilities.json").read_text()),
        "generated": datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z",
    }
    out = SITE / "data.js"
    out.write_text("window.THREADLINE_DATA = " + json.dumps(payload, indent=1) + ";\n")
    print(f"[build] wrote {out} ({out.stat().st_size} bytes, "
          f"{len(payload['cases'])} cases, {len(payload['signals'])} signals)")


if __name__ == "__main__":
    run()
