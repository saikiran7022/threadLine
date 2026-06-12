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
    trimmed = [x for x in seen if not str(x).startswith(FIXTURE_PREFIX)]
    removed = len(seen) - len(trimmed)
    seen_path.write_text(json.dumps(sorted(trimmed), indent=1))
    (DATA / "inbox.json").write_text("[]")
    (DATA / "extracted_capabilities.json").write_text("[]")
    print(f"[demo_reset] removed {removed} fixture ids from seen_ids; cleared inbox + extracted caps")


if __name__ == "__main__":
    run()
