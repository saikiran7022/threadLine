"""Remove arXiv ids from seen_ids.json so the next live run re-pulls them.

Fixture ids (fix.*) are kept. Run ONLY when intentionally reprocessing —
every removed id will be re-fetched, re-gated, and re-extracted (LLM cost).
"""
import json
from pathlib import Path

SEEN = Path(__file__).resolve().parent.parent / "data" / "seen_ids.json"


def run() -> None:
    ids = json.loads(SEEN.read_text())
    keep = sorted(i for i in ids if i.startswith("fix."))
    removed = len(ids) - len(keep)
    SEEN.write_text(json.dumps(keep, indent=2) + "\n")
    print(f"[recover] removed {removed} arXiv ids, kept {len(keep)} fixture ids")


if __name__ == "__main__":
    run()
