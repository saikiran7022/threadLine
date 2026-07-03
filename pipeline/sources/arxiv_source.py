"""
arxiv_source.py — arXiv source plugin for the ThreadLine ingest pipeline.

Polls the arXiv Atom API for recent papers in the categories defined in
taxonomy.json (bio/medical and security categories are excluded by design),
normalizes them, and returns normalized dicts for the ingest runner.

No API key required. Stdlib only.
"""
from __future__ import annotations

import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from .base import Source

ARXIV_API = "http://export.arxiv.org/api/query"
ATOM = {"a": "http://www.w3.org/2005/Atom"}
USER_AGENT = "ThreadLine/0.1 (revival-correlation-engine)"


def _load_taxonomy():
    import json
    from pathlib import Path
    ROOT = Path(__file__).resolve().parent.parent.parent
    return json.loads((ROOT / "taxonomy.json").read_text())


def _canonical_id(raw_id: str) -> str:
    """Strip a trailing version suffix ('v2', 'v10', ...) from an arXiv id.

    The Atom feed's <id> ends in the versioned slug (e.g. '2301.12345v2')
    for revised papers. Cross-source dedupe in ingest.py keys on this raw id
    against seen_ids.json, so leaving the version suffix in means a paper
    that gets revised while still inside the --days window re-enters the
    pipeline as "new" and re-runs paid gate+extract LLM calls for the same
    underlying paper. Only strips a genuine 'vN' suffix (digits only) so
    old-style ids without one (e.g. 'hep-th/9901001') are left untouched.
    """
    return re.sub(r"v\d+$", "", raw_id)


class ArxivSource(Source):
    name = "arxiv"
    label = "arXiv"

    def _fetch_category(self, cat: str, max_results: int) -> list[dict]:
        """Fetch recent submissions for one arXiv category."""
        query = urllib.parse.urlencode({
            "search_query": f"cat:{cat}",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": max_results,
        })
        req = urllib.request.Request(
            f"{ARXIV_API}?{query}",
            headers={"User-Agent": USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            tree = ET.fromstring(resp.read())

        items = []
        for entry in tree.findall("a:entry", ATOM):
            get = lambda tag: (entry.findtext(f"a:{tag}", default="", namespaces=ATOM) or "").strip()
            items.append({
                "id": _canonical_id(get("id").rsplit("/", 1)[-1]),
                "source": "arxiv",
                "category": cat,
                "title": " ".join(get("title").split()),
                "abstract": " ".join(get("summary").split()),
                "published": get("published"),
                "url": get("id"),
            })
        return items

    def fetch(self, config: dict) -> list[dict]:
        """Fetch recent papers from all taxonomy arxiv_categories.

        config may contain 'days' and 'max_per_cat' overrides.
        Defaults: days=7, max_per_cat=25.
        """
        tax = _load_taxonomy()
        max_per_cat = config.get("max_per_cat", 25)

        candidates = []
        for cat in tax.get("arxiv_categories", {}):
            if cat == "comment":
                continue
            try:
                batch = self._fetch_category(cat, max_per_cat)
                print(f"[ingest] {cat}: {len(batch)} items")
                candidates.extend(batch)
                time.sleep(3)  # arXiv API courtesy delay
            except Exception as e:
                print(f"[ingest] WARN {cat}: {e}")

        return candidates
