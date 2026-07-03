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

Fully automated (no human involvement):
    python -m pipeline.run --auto                      # mine cases → auto-accept → ingest → correlate+judge → site
    python -m pipeline.run --auto --auto-threshold 0.7 # stricter acceptance bar
    python -m pipeline.run --auto --accept-all         # accept every validated candidate
    python -m pipeline.run --auto --case-sources       # also pull from ClinicalTrials/SBIR/Patents APIs
    python -m pipeline.run --auto --no-ingest          # skip paper ingest, re-run extract/correlate only
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from . import ingest, ingest_cases, extract, correlate, build_site, derive_status, auto_accept as _auto_accept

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
        "--auto",
        action="store_true",
        help=(
            "Fully automated end-to-end run: mine cases (Wikipedia + all seed files) "
            "→ auto-accept candidates above threshold → ingest papers → extract → "
            "correlate+judge → rebuild site. No human steps required."
        ),
    )
    p.add_argument(
        "--auto-threshold",
        type=float,
        default=0.65,
        metavar="F",
        help="with --auto: min candidate confidence for auto-acceptance (default: 0.65)",
    )
    p.add_argument(
        "--accept-all",
        action="store_true",
        help="with --auto: accept every validated candidate regardless of confidence",
    )
    p.add_argument(
        "--case-sources",
        action="store_true",
        help="with --auto: also fetch case seeds from external APIs (ClinicalTrials, SBIR, Patents)",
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

    if a.auto and not a.dry_run:
        _run_auto(a, sources_filter)
        return

    if not a.no_ingest:
        ingest.run(days=a.days, max_per_cat=25, dry_run=a.dry_run,
                   sources_filter=sources_filter, config_path=a.sources_config)
    if a.cases and not a.dry_run:
        ingest_cases.run(max_pages=a.cases_max_pages)
    elif a.cases_github and not a.dry_run:
        ingest_cases.run_from_seed(
            seed_file=str(DATA_DIR / "seed_cancelled_programs.json"),
            seed_workers=a.seed_workers,
        )
    extract.run(dry_run=a.dry_run, limit=a.extract_limit, min_confidence=a.min_confidence,
                extract_workers=a.extract_workers)
    correlate.run(use_judge=a.judge and not a.dry_run, judge_workers=a.judge_workers)
    derive_status.run(dry_run=a.dry_run)
    build_site.run()
    print("=== done — open site/index.html ===")


def _run_auto(a, sources_filter) -> None:
    """Fully automated pipeline — no human steps.

    Stage order:
      1. Mine cases: Wikipedia BFS + all curated seed files (skipped if --no-ingest)
      2. (optional) External API seeds: ClinicalTrials, SBIR, Patents (skipped if --no-ingest)
      3. Auto-accept candidates above --auto-threshold
      4. Ingest new papers from all configured sources (skipped if --no-ingest)
      5. Extract capabilities (gate + JSON)
      6. Correlate + judge
      7. Rebuild site

    ``--no-ingest`` skips *all* acquisition stages (case mining + paper
    ingest) so only auto-accept-on-existing-candidates + extract/correlate
    /judge/derive_status/build_site re-run against data already on disk.
    """
    if not a.no_ingest:
        print("\n--- [auto] Stage 1: case mining (Wikipedia) ---")
        ingest_cases.run(max_pages=a.cases_max_pages)

        print("\n--- [auto] Stage 1b: case mining (curated seed files) ---")
        seed_files = sorted(DATA_DIR.glob("seed_*.json"))
        if not seed_files:
            print("[auto] no seed_*.json files found in data/, skipping")
        for sf in seed_files:
            print(f"[auto] seeding from {sf.name}")
            ingest_cases.run_from_seed(str(sf), seed_workers=a.seed_workers)

        if a.case_sources:
            print("\n--- [auto] Stage 1c: case mining (external APIs) ---")
            if not hasattr(ingest_cases, "run_from_case_sources"):
                raise NotImplementedError(
                    "--case-sources requires pipeline.ingest_cases.run_from_case_sources, "
                    "which is not implemented yet (no ClinicalTrials/SBIR/Patents ingest exists "
                    "in this repo). Re-run without --case-sources."
                )
            ingest_cases.run_from_case_sources(seed_workers=a.seed_workers)
    else:
        print("\n--- [auto] Stage 1/1b/1c: case mining — SKIPPED (--no-ingest) ---")

    print("\n--- [auto] Stage 2: auto-accept candidates ---")
    _auto_accept.run(
        threshold=a.auto_threshold,
        accept_all=a.accept_all,
        rebuild_site=False,  # site rebuilt at end of stage 6
    )

    if not a.no_ingest:
        print("\n--- [auto] Stage 3: paper ingest ---")
        ingest.run(days=a.days, max_per_cat=25, dry_run=False,
                   sources_filter=sources_filter, config_path=a.sources_config)
    else:
        print("\n--- [auto] Stage 3: paper ingest — SKIPPED (--no-ingest) ---")

    print("\n--- [auto] Stage 4: extract capabilities ---")
    extract.run(dry_run=False, limit=a.extract_limit, min_confidence=a.min_confidence,
                extract_workers=a.extract_workers)

    print("\n--- [auto] Stage 5: correlate + judge ---")
    correlate.run(use_judge=True, judge_workers=a.judge_workers)

    print("\n--- [auto] Stage 5.5: derive revival score + status ---")
    derive_status.run()

    print("\n--- [auto] Stage 6: rebuild site ---")
    build_site.run()

    print("=== auto done — open site/index.html ===")


if __name__ == "__main__":
    main()
