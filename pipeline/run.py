"""
run.py — orchestrate the full ThreadLine pipeline end to end.

    python -m pipeline.run --dry-run      # offline: fixtures + heuristics
    python -m pipeline.run                # live: arXiv + LLM extract (SDK or claude CLI)
    python -m pipeline.run --judge        # live + LLM relevance judging
    python -m pipeline.run --extract-limit 25   # chunk extract (quota-friendly)
"""
from __future__ import annotations

import argparse
import os

from . import ingest_arxiv, ingest_cases, extract, correlate, build_site


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--judge", action="store_true")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--cases", action="store_true",
                   help="also mine stalled-case candidates from Wikipedia (live only)")
    p.add_argument("--cases-max-pages", type=int, default=40, metavar="N")
    p.add_argument(
        "--extract-limit",
        type=int,
        default=None,
        metavar="N",
        help="process at most N inbox papers in extract (live mode chunking; rest stay queued)",
    )
    p.add_argument(
        "--verify-llm-clis",
        action="store_true",
        help=(
            "check that every CLI provider in the resolved LLM chains is on PATH "
            "and authenticated before running the pipeline. "
            "Also triggered by THREADLINE_VERIFY_CLIS=1."
        ),
    )
    a = p.parse_args()

    if a.verify_llm_clis or os.environ.get("THREADLINE_VERIFY_CLIS") == "1":
        from .verify_llm_clis import verify_llm_clis
        verify_llm_clis()

    print("=== ThreadLine pipeline ===")
    ingest_arxiv.run(days=a.days, max_per_cat=25, dry_run=a.dry_run)
    extract.run(dry_run=a.dry_run, limit=a.extract_limit)
    correlate.run(use_judge=a.judge and not a.dry_run)
    build_site.run()
    if a.cases and not a.dry_run:
        ingest_cases.run(max_pages=a.cases_max_pages)
    print("=== done — open site/index.html ===")


if __name__ == "__main__":
    main()
