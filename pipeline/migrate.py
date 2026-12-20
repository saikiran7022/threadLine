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

        # ── inbox papers ───────────────────────────────────────────────────
        inbox_path = DATA / "inbox.json"
        if inbox_path.exists():
            inbox = json.loads(inbox_path.read_text())
            for paper in inbox:
                upsert_paper(conn, paper)
            stats["papers"] += len(inbox)
            print(f"[migrate] inbox papers: {len(inbox)}")

        # Both the archive and the pending queue embed paper context.
        for filename in ("processed_capabilities.json", "extracted_capabilities.json"):
            path = DATA / filename
            if not path.exists():
                continue
            for entry in json.loads(path.read_text()):
                paper_id = (entry.get("source_id") or entry.get("arxiv_id")
                            or entry.get("paper_id") or entry.get("id"))
                if not paper_id:
                    continue
                upsert_paper(conn, {
                    **entry,
                    "id": paper_id,
                    "title": entry.get("source_title") or entry.get("paper_title") or entry.get("title", ""),
                    "url": entry.get("source_url") or entry.get("url") or entry.get("link", ""),
                })
                existing = conn.execute(
                    "SELECT id FROM capabilities WHERE paper_id=? AND description=?",
                    (paper_id, entry.get("capability", entry.get("description", ""))),
                ).fetchone()
                if not existing:
                    insert_capability(conn, paper_id, entry)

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

        stats["papers"] = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        stats["caps"] = conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0]
    print(f"[migrate] done: {stats}")
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Migrate JSON data into SQLite.")
    p.add_argument("--db", default=str(DB_PATH), help="SQLite DB path")
    a = p.parse_args()
    run(db_path=a.db)
