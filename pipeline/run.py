"""
run.py — orchestrate the full ThreadLine pipeline end to end.

    python -m pipeline.run --dry-run      # offline: fixtures + heuristics
    python -m pipeline.run                # live: arXiv + LLM extract (SDK or claude CLI)
    python -m pipeline.run --judge        # live + LLM relevance judging
    python -m pipeline.run --extract-limit 25   # chunk extract (quota-friendly)
    python -m pipeline.run --min-confidence 0.5 # filter low-confidence caps
    python -m pipeline.run --no-ingest    # skip ingest, re-run extract/correlate only
    python -m pipeline.run --source arxiv,semantic_scholar  # filter sources
    python -m pipeline.run --cases-github --no-ingest  # mine cases from seed data
    python -m pipeline.run --cases-github --no-ingest --seed-workers 4
    python -m pipeline.run --extract-workers 8         # parallel extract (default 5)
    python -m pipeline.run --judge --judge-workers 8   # parallel judge (default 5)
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from . import ingest, ingest_cases, extract, correlate, build_site

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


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
        "--min-confidence",
        type=float,
        default=0.0,
        metavar="F",
        help="skip capabilities below confidence threshold 0.0-1.0 (default: 0.0 = accept all)",
    )
    p.add_argument(
        "--source",
        type=str,
        default=None,
        metavar="SRC,...",
        help="comma-separated source names to ingest (default: all enabled in config)",
    )
    p.add_argument(
        "--sources-config",
        type=str,
        default=None,
        metavar="PATH",
        help="path to custom sources config JSON (default: data/sources_config.json or example)",
    )
    p.add_argument(
        "--no-ingest",
        action="store_true",
        help="skip the ingest stage (re-run extract/correlate only)",
    )
    p.add_argument(
        "--cases-github",
        action="store_true",
        help="mine cases from seed_cancelled_programs.json instead of Wikipedia",
    )
    p.add_argument(
        "--seed-workers",
        type=int,
        default=None,
        metavar="N",
        help="with --cases-github: parallel curated-seed LLM workers "
        "(default THREADLINE_SEED_WORKERS or 4)",
    )
    p.add_argument(
        "--extract-workers",
        type=int,
        default=None,
        metavar="N",
        help="parallel gate/extract LLM workers (default THREADLINE_EXTRACT_WORKERS or 5)",
    )
    p.add_argument(
        "--judge-workers",
        type=int,
        default=None,
        metavar="N",
        help="with --judge: parallel judge LLM workers (default THREADLINE_JUDGE_WORKERS or 5)",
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
    sources_filter = None
    if a.source:
        sources_filter = [s.strip() for s in a.source.split(",") if s.strip()]
    if not a.no_ingest:
        ingest.run(days=a.days, max_per_cat=25, dry_run=a.dry_run,
                   sources_filter=sources_filter, config_path=a.sources_config)
    extract.run(dry_run=a.dry_run, limit=a.extract_limit, min_confidence=a.min_confidence,
                extract_workers=a.extract_workers)
    correlate.run(use_judge=a.judge and not a.dry_run, judge_workers=a.judge_workers)
    build_site.run()
    if a.cases and not a.dry_run:
        ingest_cases.run(max_pages=a.cases_max_pages)
    elif a.cases_github and not a.dry_run:
        ingest_cases.run_from_seed(
            seed_file=str(DATA_DIR / "seed_cancelled_programs.json"),
            seed_workers=a.seed_workers,
        )
    print("=== done — open site/index.html ===")


if __name__ == "__main__":
    main()
