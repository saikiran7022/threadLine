"""
auto_accept.py — automatically promote case candidates to cases.json.

Replaces the human ``make review`` step: all validated candidates whose
extracted confidence meets or exceeds ``threshold`` are immediately published
to ``data/cases.json``.  Candidates below the threshold stay in
``data/case_candidates.json`` for optional manual review later.

Usage:
    # As a module (called from run.py --auto):
    from pipeline.auto_accept import run as auto_accept
    auto_accept(threshold=0.65)

    # Standalone:
    python -m pipeline.auto_accept
    python -m pipeline.auto_accept --threshold 0.70
    python -m pipeline.auto_accept --accept-all   # ignore confidence, accept if valid
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from . import build_site
from .ingest_cases import CASE_KEYS, _validate
from .db import DB_PATH, conn_ctx, init_db, upsert_case

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES = DATA / "cases.json"
CANDIDATES = DATA / "case_candidates.json"
LEDGER = DATA / "seen_case_pages.json"
TAXONOMY = ROOT / "taxonomy.json"

DEFAULT_THRESHOLD = 0.65


def parse_confidence(raw, title: str = "?", log_prefix: str = "[auto-accept]") -> float:
    """Coerce a candidate's raw ``confidence`` field to a float, falling back
    to 0.0 (with a printed WARN) for null/missing/non-numeric values.

    Shared by ``auto_accept.run`` and ``review_cases.run`` so both
    acceptance code paths handle a hand-edited or malformed ``confidence``
    identically instead of one silently passing bad data through.
    """
    try:
        result = float(raw or 0.0)
    except (TypeError, ValueError):
        print(f"{log_prefix} WARN unparsable confidence {raw!r} "
              f"for {title!r}; treating as 0.0")
        return 0.0
    if not math.isfinite(result):
        print(f"{log_prefix} WARN unparsable confidence {raw!r} "
              f"for {title!r}; treating as 0.0")
        return 0.0
    return result


def run(
    threshold: float = DEFAULT_THRESHOLD,
    accept_all: bool = False,
    rebuild_site: bool = True,
) -> dict:
    """Promote candidates above *threshold* confidence to cases.json.

    Parameters
    ----------
    threshold:
        Minimum ``confidence`` value (0.0–1.0) for auto-acceptance.
        Candidates below this stay in case_candidates.json.
    accept_all:
        If True, ignore confidence and accept every validated candidate.
    rebuild_site:
        Whether to rebuild ``site/data.js`` after accepting.

    Returns
    -------
    dict with keys: accepted, low_conf, invalid, remaining
    """
    cases = json.loads(CASES.read_text()) if CASES.exists() else []
    candidates = json.loads(CANDIDATES.read_text()) if CANDIDATES.exists() else []
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    tax = json.loads(TAXONOMY.read_text())

    if not candidates:
        print("[auto-accept] no candidates in queue")
        return {"accepted": 0, "low_conf": 0, "invalid": 0, "remaining": 0}

    used_ids = {c["id"] for c in cases}
    kept: list[dict] = []
    newly_published: list[dict] = []
    accepted = low_conf = invalid = 0

    for rec in candidates:
        title = rec.get("title", rec.get("source_page", "?"))
        conf = parse_confidence(rec.get("confidence"), title=title)

        if not accept_all and conf < threshold:
            kept.append(rec)
            low_conf += 1
            print(f"[auto-accept] LOW-CONF ({conf:.2f} < {threshold:.2f}) keep: {title}")
            continue

        # Re-validate before promoting (taxonomy/fields may have changed)
        err = _validate(rec, tax, used_ids)
        if err:
            kept.append(rec)
            invalid += 1
            print(f"[auto-accept] INVALID ({err}) keep: {title}")
            continue

        published = {k: rec[k] for k in CASE_KEYS if k in rec}
        published["source_url"] = rec.get("source_url", "")
        published["confidence"] = conf
        cases.append(published)
        newly_published.append(published)
        used_ids.add(rec["id"])

        ledger_key = rec.get("source_page", title)
        ledger[ledger_key] = "published"
        accepted += 1
        print(f"[auto-accept] ACCEPTED ({conf:.2f}) {title} [{rec.get('blockerType', '?')}]")

    CASES.write_text(json.dumps(cases, indent=1, ensure_ascii=False))
    CANDIDATES.write_text(json.dumps(kept, indent=1, ensure_ascii=False))
    LEDGER.write_text(json.dumps(ledger, indent=1, ensure_ascii=False))

    summary = {
        "accepted": accepted,
        "low_conf": low_conf,
        "invalid": invalid,
        "remaining": len(kept),
    }
    print(
        f"[auto-accept] done: {accepted} accepted, {low_conf} low-conf, "
        f"{invalid} invalid → {len(cases)} total cases, {len(kept)} candidates remain"
    )

    # Sync newly-accepted cases to SQLite (not the whole corpus)
    if accepted:
        try:
            init_db()
            with conn_ctx() as conn:
                for case in newly_published:
                    upsert_case(conn, case)
            print(f"[auto-accept] synced {accepted} cases → SQLite")
        except Exception as e:
            print(f"[auto-accept] WARN SQLite sync failed (non-fatal): {e}")

    if accepted and rebuild_site:
        build_site.run()

    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Auto-promote case candidates to cases.json by confidence threshold."
    )
    p.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD,
        metavar="F",
        help=f"min confidence for auto-acceptance (default: {DEFAULT_THRESHOLD})",
    )
    p.add_argument(
        "--accept-all",
        action="store_true",
        help="ignore confidence score — accept every validated candidate",
    )
    p.add_argument(
        "--no-site",
        action="store_true",
        help="skip site rebuild after accepting",
    )
    a = p.parse_args()
    run(threshold=a.threshold, accept_all=a.accept_all, rebuild_site=not a.no_site)
