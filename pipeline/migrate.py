"""
migrate.py — one-shot import of existing JSON data into SQLite.

Reads:
  data/cases.json
  data/signals.json
  data/processed_capabilities.json  (capabilities with paper context)
  data/inbox.json                   (unprocessed papers)

Safe to rerun — upserts on conflict.

Usage:
    python -m pipeline.migrate
    python -m pipeline.migrate --db data/threadline.db
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .db import DB_PATH, conn_ctx, init_db, insert_capability, upsert_case, upsert_paper, upsert_signal

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def run(db_path=DB_PATH) -> dict:
    init_db(db_path)

    stats = {"cases": 0, "papers": 0, "caps": 0, "signals": 0}

    with conn_ctx(db_path) as conn:
        # ── cases ──────────────────────────────────────────────────────────
        cases_path = DATA / "cases.json"
        if cases_path.exists():
            cases = json.loads(cases_path.read_text())
            for rec in cases:
                upsert_case(conn, rec)
            stats["cases"] = len(cases)
            print(f"[migrate] cases: {len(cases)}")

            # Prune DB rows for cases removed from cases.json since the last
            # migrate run -- otherwise deleted cases live on forever in a
            # persisted DB (round-4's dedup cleanup scripts, e.g.
            # merge_suffix_collision_dupes_r4.py, remove cases from the JSON
            # exactly like this). Guard against an empty/corrupted JSON file
            # so a truncated cases.json can't wipe the whole table.
            if len(cases) == 0:
                print("[migrate] warning: cases.json is empty -- skipping stale-row prune")
            else:
                ids = [c["id"] for c in cases]
                placeholders = ",".join("?" * len(ids))
                deleted = conn.execute(
                    f"DELETE FROM cases WHERE id NOT IN ({placeholders})", ids
                ).rowcount
                if deleted:
                    print(f"[migrate] pruned {deleted} stale case(s) no longer in cases.json")

        # ── inbox papers ───────────────────────────────────────────────────
        inbox_path = DATA / "inbox.json"
        if inbox_path.exists():
            inbox = json.loads(inbox_path.read_text())
            for paper in inbox:
                upsert_paper(conn, paper)
            stats["papers"] += len(inbox)
            print(f"[migrate] inbox papers: {len(inbox)}")

        # ── processed capabilities (includes paper metadata) ───────────────
        proc_path = DATA / "processed_capabilities.json"
        if proc_path.exists():
            processed = json.loads(proc_path.read_text())
            seen_papers: set[str] = set()
            for entry in processed:
                # Each entry may have paper context embedded. extract.py writes
                # source_id/source_title/source_url/published (see extract.py
                # ~lines 194, 262); fall back to the older arxiv_id/paper_id/id
                # keys for any legacy-format files.
                paper_id = entry.get("source_id") or entry.get("arxiv_id") or entry.get("paper_id") or entry.get("id", "")
                if not paper_id:
                    continue
                if paper_id not in seen_papers:
                    paper_rec = {
                        "id": paper_id,
                        "title": entry.get("source_title", entry.get("paper_title", entry.get("title", ""))),
                        "abstract": entry.get("abstract", entry.get("summary", "")),
                        "source": entry.get("source", "arxiv"),
                        "url": entry.get("source_url", entry.get("url", entry.get("link", ""))),
                        "published": entry.get("published", ""),
                    }
                    upsert_paper(conn, paper_rec)
                    seen_papers.add(paper_id)
                    stats["papers"] += 1

                cap = {
                    "capability": entry.get("capability", entry.get("description", "")),
                    "blocker_classes": entry.get("blocker_classes", []),
                    "maturity": entry.get("maturity"),
                    "confidence": entry.get("confidence"),
                    "field": entry.get("field", ""),
                }
                insert_capability(conn, paper_id, cap)
                stats["caps"] += 1
            print(f"[migrate] capabilities: {stats['caps']} from {len(seen_papers)} papers")

        # ── extracted capabilities (current queue) ─────────────────────────
        ext_path = DATA / "extracted_capabilities.json"
        if ext_path.exists():
            extracted = json.loads(ext_path.read_text())
            for entry in extracted:
                paper_id = entry.get("source_id") or entry.get("arxiv_id") or entry.get("paper_id") or entry.get("id", "")
                if paper_id:
                    # Ensure the referencing paper row exists (FK: capabilities.paper_id -> papers.id)
                    upsert_paper(conn, {
                        "id": paper_id,
                        "title": entry.get("source_title", entry.get("paper_title", entry.get("title", ""))),
                        "abstract": entry.get("abstract", entry.get("summary", "")),
                        "source": entry.get("source", "arxiv"),
                        "url": entry.get("source_url", entry.get("url", entry.get("link", ""))),
                        "published": entry.get("published", ""),
                    })
                    cap = {
                        "capability": entry.get("capability", entry.get("description", "")),
                        "blocker_classes": entry.get("blocker_classes", []),
                        "maturity": entry.get("maturity"),
                        "confidence": entry.get("confidence"),
                        "field": entry.get("field", ""),
                    }
                    insert_capability(conn, paper_id, cap)
            print(f"[migrate] extracted capabilities (queue): {len(extracted)}")

        # ── signals ────────────────────────────────────────────────────────
        signals_path = DATA / "signals.json"
        if signals_path.exists():
            signals = json.loads(signals_path.read_text())
            # Ensure all referenced papers exist first (stub insert)
            for sig in signals:
                for src in sig.get("sources", []):
                    pid = src.get("arxiv_id") or src.get("url", "")
                    if pid:
                        upsert_paper(conn, {
                            "id": pid,
                            "title": src.get("title", ""),
                            "abstract": "",
                            "source": "arxiv",
                            "url": src.get("url", ""),
                            "published": "",
                        })
            for sig in signals:
                case_id = sig.get("caseId")
                if not case_id:
                    # Missing/None/empty caseId (e.g. a malformed or mis-merged
                    # signals.json entry) -- treat the same as an orphaned
                    # caseId: warn and skip, rather than silently inserting a
                    # ghost signal row with case_id=NULL (signals.case_id has
                    # no NOT NULL constraint, so this would otherwise succeed).
                    print(f"[migrate] warning: skipping signal with missing caseId: {sig.get('headline', '')!r}")
                    continue

                # Only proceed if the referenced case exists (avoid FK failure --
                # signals.case_id REFERENCES cases(id), and cases.json/signals.json
                # can drift, e.g. a case later removed/renamed).
                case_exists = conn.execute(
                    "SELECT 1 FROM cases WHERE id=?", (case_id,)
                ).fetchone()
                if not case_exists:
                    print(f"[migrate] warning: skipping signal with orphaned caseId={case_id!r} (no matching case)")
                    continue

                paper_id = None
                sources = sig.get("sources", [])
                if sources:
                    pid = sources[0].get("arxiv_id") or sources[0].get("url", "")
                    # Only set if we can verify it exists (avoid FK failure)
                    if pid:
                        exists = conn.execute(
                            "SELECT 1 FROM papers WHERE id=?", (pid,)
                        ).fetchone()
                        paper_id = pid if exists else None
                upsert_signal(conn, sig, paper_id=paper_id)
                stats["signals"] += 1
            print(f"[migrate] signals: {len(signals)}")

    print(f"[migrate] done: {stats}")
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Migrate JSON data into SQLite.")
    p.add_argument("--db", default=str(DB_PATH), help="SQLite DB path")
    a = p.parse_args()
    run(db_path=a.db)
