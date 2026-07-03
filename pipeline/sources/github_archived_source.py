"""
GitHub archived-repository discovery source for ThreadLine.
Finds stalled hardware/software projects via GitHub search API.

No API key required, but set GITHUB_TOKEN env var for higher rate limits
(5000 req/hr vs 60 req/hr unauthenticated).
"""
from __future__ import annotations
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from .base import Source

API = "https://api.github.com"
USER_AGENT = "ThreadLine/0.1 (revival-correlation-engine; contact: lingadallysaikiran001@gmail.com)"

SEARCH_QUERIES = [
    # Hardware / manufacturing projects
    "archived:true topic:hardware pushed:>2020-01-01",
    "archived:true topic:cad pushed:>2020-01-01",
    "archived:true topic:3d-printing pushed:>2020-01-01",
    "archived:true topic:cnc pushed:>2020-01-01",
    # Energy / battery projects
    "archived:true topic:battery pushed:>2020-01-01",
    "archived:true topic:solar pushed:>2020-01-01",
    "archived:true topic:energy pushed:>2020-01-01",
    # Aerospace / drone projects
    "archived:true topic:drone pushed:>2020-01-01",
    "archived:true topic:rocket pushed:>2020-01-01",
    "archived:true topic:satellite pushed:>2020-01-01",
    # Materials / chemistry
    "archived:true topic:materials-science pushed:>2020-01-01",
    "archived:true topic:simulation pushed:>2020-01-01",
    # Robotics / autonomy
    "archived:true topic:robotics pushed:>2020-01-01",
    "archived:true topic:autonomous pushed:>2020-01-01",
    # Fusion / advanced energy
    "archived:true topic:fusion pushed:>2020-01-01",
    "archived:true topic:nuclear pushed:>2020-01-01",
]


class GitHubArchivedSource(Source):
    name = "github_archived"
    label = "GitHub Archived Repos"

    def _auth_header(self) -> dict:
        """Return auth header if GITHUB_TOKEN is available."""
        token = os.environ.get("GITHUB_TOKEN", "")
        if token:
            return {"Authorization": f"Bearer {token}"}
        return {}

    def fetch(self, config: dict) -> list[dict]:
        per_page = min(config.get("per_page", 10), 30)
        max_total = config.get("max_results", 50)

        all_repos: list[dict] = []
        seen: set[str] = set()

        for query in SEARCH_QUERIES:
            if len(all_repos) >= max_total:
                break

            params = {
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": per_page,
            }
            qs = urllib.parse.urlencode(params)
            req = urllib.request.Request(
                f"{API}/search/repositories?{qs}",
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/vnd.github.v3+json",
                    **self._auth_header(),
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read())
            except urllib.error.HTTPError as e:
                if e.code in (403, 429):
                    print(f"[github_archived] WARN rate-limited (HTTP {e.code}) on query "
                          f"'{query[:40]}...' — stopping remaining queries early")
                    break
                print(f"[github_archived] WARN query '{query[:40]}...': {e}")
                time.sleep(5)
                continue
            except Exception as e:
                print(f"[github_archived] WARN query '{query[:40]}...': {e}")
                time.sleep(5)
                continue

            for repo in data.get("items", []):
                rid = str(repo.get("id", ""))
                if rid in seen or len(all_repos) >= max_total:
                    continue
                seen.add(rid)

                description = repo.get("description") or ""
                readme_text = ""
                try:
                    readme_url = f"{API}/repos/{repo['full_name']}/readme"
                    rreq = urllib.request.Request(
                        readme_url,
                        headers={
                            "User-Agent": USER_AGENT,
                            "Accept": "application/vnd.github.v3.raw",
                            **self._auth_header(),
                        },
                    )
                    with urllib.request.urlopen(rreq, timeout=15) as rresp:
                        readme_text = rresp.read().decode("utf-8", errors="replace")[:3000]
                except Exception:
                    pass  # README is optional enrichment

                abstract = description
                if readme_text:
                    abstract += "\n\n" + readme_text

                all_repos.append({
                    "id": rid,
                    "source": "github_archived",
                    "title": repo.get("full_name", ""),
                    "abstract": abstract[:3000],
                    "published": repo.get("pushed_at") or repo.get("created_at", ""),
                    "url": repo.get("html_url", ""),
                    "category": f"archived:{repo.get('language') or 'unknown'}",
                })

            time.sleep(1.5)  # rate limit: 60/hr without token

        print(f"[github_archived] fetched {len(all_repos)} archived repos")
        return all_repos
