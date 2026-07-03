"""
Semantic Scholar API source plugin for ThreadLine.
Fetches recent papers by keyword search mapped to taxonomy blocker classes.
"""
from __future__ import annotations
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from .base import Source

API = "https://api.semanticscholar.org/graph/v1/paper/search"
USER_AGENT = "ThreadLine/0.1 (revival-correlation-engine; contact: lingadallysaikiran001@gmail.com)"

SEARCH_TERMS = {
    "energy.density": [
        "solid state battery electrolyte", "lithium metal anode dendrite",
        "sodium ion battery cathode", "high energy density capacitor"
    ],
    "compute.cost": [
        "efficient training large model", "surrogate model simulation",
        "neural network inference optimization", "reduced order model"
    ],
    "material.limits": [
        "high strength lightweight alloy", "corrosion resistant coating",
        "composite material aerospace structural", "ceramic matrix composite"
    ],
    "extraction.cost": [
        "enhanced geothermal drilling", "deep borehole sensing",
        "hard rock penetration rate", "directional drilling automation"
    ],
    "interface.efficiency": [
        "membrane power density salinity", "nanofluidic transport efficiency",
        "multi-junction photovoltaic efficiency", "ion exchange membrane"
    ],
    "regulation.trust": [
        "digital twin regulatory licensing", "probabilistic safety assessment",
        "autonomous system certification framework"
    ],
    "manufacturing.precision": [
        "additive manufacturing tolerance metal", "roll-to-roll flexible electronics",
        "nanofabrication wafer scale", "precision machining micron"
    ],
    "sensing.observability": [
        "fiber optic distributed acoustic sensing", "in-situ monitoring subsurface",
        "remote sensing SAR satellite", "structural health monitoring embedded"
    ],
    "autonomy.control": [
        "autonomous flight control reinforcement", "model predictive control drone",
        "swarm robotics coordination", "self-driving sensor fusion"
    ],
    "forecasting.uncertainty": [
        "weather nowcasting deep learning", "uncertainty quantification climate model",
        "ensemble forecasting machine learning", "probabilistic forecast renewable"
    ],
}


class SemanticScholarSource(Source):
    name = "semantic_scholar"
    label = "Semantic Scholar"

    def fetch(self, config: dict) -> list[dict]:
        limit = min(config.get("max_results", 50), 100)
        years_back = config.get("years_back", 2)
        current_year = datetime.now(timezone.utc).year
        year_range = f"{current_year - years_back}-{current_year}"

        all_papers: list[dict] = []
        seen_ids: set[str] = set()
        rate_limited = False

        for blocker_id, terms in SEARCH_TERMS.items():
            if rate_limited:
                break
            for term in terms:
                if len(all_papers) >= limit:
                    break
                query = urllib.parse.urlencode({
                    "query": term,
                    "limit": min(20, limit - len(all_papers)),
                    "year": year_range,
                    "fields": "title,abstract,url,publicationDate,year,fieldsOfStudy,externalIds",
                })
                req = urllib.request.Request(
                    f"{API}?{query}",
                    headers={"User-Agent": USER_AGENT},
                )
                try:
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        data = json.loads(resp.read())
                except urllib.error.HTTPError as e:
                    if e.code in (403, 429):
                        print(f"[semantic_scholar] WARN rate-limited (HTTP {e.code}) on term "
                              f"'{term}' — stopping remaining queries early")
                        rate_limited = True
                        break
                    print(f"[semantic_scholar] WARN term '{term}': {e}")
                    time.sleep(3)
                    continue
                except Exception as e:
                    print(f"[semantic_scholar] WARN term '{term}': {e}")
                    time.sleep(3)
                    continue

                for paper in data.get("data", []):
                    try:
                        pid = paper.get("paperId") or (paper.get("externalIds") or {}).get("DOI", "")
                        if not pid or pid in seen_ids:
                            continue
                        seen_ids.add(pid)
                        abstract = paper.get("abstract") or ""
                        all_papers.append({
                            "id": pid,
                            "source": "semantic_scholar",
                            "title": paper.get("title", ""),
                            "abstract": " ".join(abstract.split()),
                            "published": paper.get("publicationDate") or str(paper.get("year", "")),
                            "url": paper.get("url", ""),
                            "category": blocker_id,
                        })
                    except Exception as e:
                        print(f"[semantic_scholar] WARN malformed paper record, skipping: {e}")
                        continue
                time.sleep(1.5)  # rate limit: ~1 req/s

        print(f"[semantic_scholar] fetched {len(all_papers)} papers")
        return all_papers
