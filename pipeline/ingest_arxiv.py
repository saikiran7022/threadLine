"""
ingest_arxiv.py — Stage 1: harvest fresh capability signals from arXiv.

Polls the arXiv Atom API for recent papers in the categories defined in
taxonomy.json (bio/medical and security categories are excluded by design),
normalizes them, and dedupes against a local seen-ids ledger.

No API key required. Stdlib only.

Usage:
    python -m pipeline.ingest_arxiv --days 7 --max 50
    python -m pipeline.ingest_arxiv --dry-run        # use bundled fixtures, no network
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LEDGER = DATA / "seen_ids.json"
INBOX = DATA / "inbox.json"          # normalized, un-extracted items
FIXTURES = Path(__file__).parent / "fixtures" / "arxiv_sample.json"

ARXIV_API = "http://export.arxiv.org/api/query"
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def load_taxonomy() -> dict:
    return json.loads((ROOT / "taxonomy.json").read_text())


def _load_json(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def fetch_category(cat: str, max_results: int = 25) -> list[dict]:
    """Fetch recent submissions for one arXiv category."""
    query = urllib.parse.urlencode({
        "search_query": f"cat:{cat}",
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    })
    req = urllib.request.Request(
        f"{ARXIV_API}?{query}",
        headers={"User-Agent": "ThreadLine/0.1 (revival-correlation-engine)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        tree = ET.fromstring(resp.read())

    items = []
    for entry in tree.findall("a:entry", ATOM):
        get = lambda tag: (entry.findtext(f"a:{tag}", default="", namespaces=ATOM) or "").strip()
        items.append({
            "id": get("id").rsplit("/", 1)[-1],
            "source": "arxiv",
            "category": cat,
            "title": " ".join(get("title").split()),
            "abstract": " ".join(get("summary").split()),
            "published": get("published"),
            "url": get("id"),
        })
    return items


def run(days: int, max_per_cat: int, dry_run: bool) -> list[dict]:
    tax = load_taxonomy()
    seen: set[str] = set(_load_json(LEDGER, []))
    inbox: list[dict] = _load_json(INBOX, [])
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    if dry_run:
        candidates = json.loads(FIXTURES.read_text())
        print(f"[ingest] dry-run: loaded {len(candidates)} fixture items")
    else:
        candidates = []
        for cat in tax["arxiv_categories"]:
            if cat == "comment":
                continue
            try:
                batch = fetch_category(cat, max_per_cat)
                print(f"[ingest] {cat}: {len(batch)} items")
                candidates.extend(batch)
                time.sleep(3)  # arXiv API courtesy delay
            except Exception as e:  # network hiccups shouldn't kill the run
                print(f"[ingest] WARN {cat}: {e}")

    fresh = []
    for it in candidates:
        if it["id"] in seen:
            continue
        try:
            pub = datetime.fromisoformat(it["published"].replace("Z", "+00:00"))
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            if pub < cutoff:
                continue
        except (ValueError, KeyError, TypeError, AttributeError):
            pass  # keep items with unparsable dates; extractor can judge
        seen.add(it["id"])
        fresh.append(it)

    inbox.extend(fresh)
    DATA.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(sorted(seen), indent=1))
    INBOX.write_text(json.dumps(inbox, indent=1))
    print(f"[ingest] {len(fresh)} new items -> inbox ({len(inbox)} pending extraction)")
    return fresh


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--max", type=int, default=25, help="max results per category")
    p.add_argument("--dry-run", action="store_true", help="use bundled fixtures, no network")
    a = p.parse_args()
    run(a.days, a.max, a.dry_run)
