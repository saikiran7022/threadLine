"""
run.py — orchestrate the full ThreadLine pipeline end to end.

    python -m pipeline.run --dry-run      # offline: fixtures + heuristics
    python -m pipeline.run                # live: arXiv + LLM extract (SDK or claude CLI)
    python -m pipeline.run --judge        # live + LLM relevance judging
    python -m pipeline.run --extract-limit 25   # chunk extract (quota-friendly)
"""
from __future__ import annotations

import argparse

from . import ingest_arxiv, extract, correlate, build_site


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--judge", action="store_true")
    p.add_argument("--days", type=int, default=7)
    p.add_argument(
        "--extract-limit",
        type=int,
        default=None,
        metavar="N",
        help="process at most N inbox papers in extract (live mode chunking; rest stay queued)",
    )
    a = p.parse_args()

    print("=== ThreadLine pipeline ===")
    ingest_arxiv.run(days=a.days, max_per_cat=25, dry_run=a.dry_run)
    extract.run(dry_run=a.dry_run, limit=a.extract_limit)
    correlate.run(use_judge=a.judge and not a.dry_run)
    build_site.run()
    print("=== done — open site/index.html ===")


if __name__ == "__main__":
    main()
