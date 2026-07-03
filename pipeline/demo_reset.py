"""Reset fixture ids so make demo re-ingests and correlates fresh pipeline signals."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIXTURE_PREFIX = "fix."


def run() -> None:
    seen_path = DATA / "seen_ids.json"
    seen = json.loads(seen_path.read_text()) if seen_path.exists() else []
    # Fixture ids may be stored bare ('fix.0001', pre-refactor format) or
    # prefixed with a source name ('arxiv:fix.0001', current ingest.py
    # format). Match on the unprefixed suffix so either form is trimmed.
    trimmed = [
        x for x in seen
        if not str(x).split(":", 1)[-1].startswith(FIXTURE_PREFIX)
    ]
    removed = len(seen) - len(trimmed)
    seen_path.write_text(json.dumps(sorted(trimmed), indent=1))
    (DATA / "inbox.json").write_text("[]")
    (DATA / "extracted_capabilities.json").write_text("[]")
    print(f"[demo_reset] removed {removed} fixture ids from seen_ids; cleared inbox + extracted caps")


if __name__ == "__main__":
    run()
