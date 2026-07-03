"""
rss_source.py — RSS/Atom feed news source for ThreadLine ingest.

Fetches applied-research and pilot-project signals from technology news feeds
that academic paper APIs miss. Uses stdlib only (urllib, xml.etree.ElementTree).
"""
from __future__ import annotations

import hashlib
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from .base import Source

USER_AGENT = "ThreadLine/0.1 (revival-correlation-engine; contact: lingadallysaikiran001@gmail.com)"

FEEDS: dict[str, str] = {
    "IEEE Spectrum Energy": "https://spectrum.ieee.org/feeds/topic/energy.rss",
    "IEEE Spectrum Computing": "https://spectrum.ieee.org/feeds/topic/computing.rss",
    "IEEE Spectrum Robotics": "https://spectrum.ieee.org/feeds/topic/robotics.rss",
    "IEEE Spectrum Transportation": "https://spectrum.ieee.org/feeds/topic/transportation.rss",
    "Science Daily: Materials": "https://www.sciencedaily.com/rss/matter_energy/materials_science.xml",
    "Science Daily: Energy": "https://www.sciencedaily.com/rss/matter_energy/energy_technology.xml",
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "Ars Technica Science": "https://feeds.arstechnica.com/arstechnica/science",
}

FEED_CATEGORY_MAP: dict[str, str] = {
    "IEEE Spectrum Energy": "energy.density",
    "IEEE Spectrum Computing": "compute.cost",
    "IEEE Spectrum Robotics": "autonomy.control",
    "IEEE Spectrum Transportation": "material.limits",
    "Science Daily: Materials": "material.limits",
    "Science Daily: Energy": "energy.density",
    "MIT Technology Review": "general",
    "Ars Technica Science": "general",
}

_HTML_RE = re.compile(r"<[^>]+>")


def _strip_html(text: str) -> str:
    """Remove HTML tags and collapse whitespace."""
    return " ".join(_HTML_RE.sub(" ", text).split())


def _parse_date(raw: str) -> datetime | None:
    """Try to parse a date string from multiple common feed formats.

    Attempts (in order): RFC 2822, ISO 8601 with timezone, ISO 8601 with 'Z',
    plain ISO 8601 date, "%a, %d %b %Y %H:%M:%S %z" (alternate RFC 2822).
    Returns a timezone-aware datetime or None.
    """
    if not raw or not raw.strip():
        return None
    raw = raw.strip()

    formats: list[str] = []
    # ISO 8601 variants
    for fmt in [
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
    ]:
        formats.append(fmt)

    # strptime-based attempts for ISO variants
    for fmt in formats:
        try:
            dt = datetime.strptime(raw, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue

    # ISO 8601 with trailing 'Z'
    if raw.endswith("Z"):
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            return dt
        except ValueError:
            pass

    # RFC 2822 via email.utils (handles timezone offsets like +0000, -0500)
    try:
        return parsedate_to_datetime(raw)
    except (ValueError, TypeError):
        pass

    # Alternate RFC 2822 with named timezone fallback
    try:
        return datetime.strptime(raw, "%a, %d %b %Y %H:%M:%S %z")
    except ValueError:
        pass

    return None


def _text(element: ET.Element, tag: str) -> str:
    """Get text content of a direct child element, stripping whitespace."""
    child = element.find(tag)
    if child is not None and child.text:
        return child.text.strip()
    return ""


def _text_ns(element: ET.Element, tag: str, ns: dict[str, str]) -> str:
    """Get text content of a namespaced child element."""
    child = element.find(tag, ns)
    if child is not None and child.text:
        return child.text.strip()
    return ""


def _parse_feed(raw_bytes: bytes) -> list[dict]:
    """Parse RSS 2.0 or Atom XML and return a list of normalized item dicts.

    Each dict has keys: title, abstract, published, url.
    """
    try:
        root = ET.fromstring(raw_bytes)
    except ET.ParseError:
        return []

    items: list[dict] = []

    # RSS 2.0: <item> elements
    for item in root.findall(".//item"):
        title = _text(item, "title")
        desc = _text(item, "description")
        pubdate = _text(item, "pubDate")
        link = _text(item, "link")
        if title:
            items.append({
                "title": title,
                "abstract": _strip_html(desc)[:2000],
                "published": pubdate,
                "url": link,
            })

    # Atom: <entry> elements (only if no RSS items were found)
    if not items:
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        for entry in root.findall(".//atom:entry", ns):
            title = _text_ns(entry, "atom:title", ns)
            summary = _text_ns(entry, "atom:summary", ns)
            published = _text_ns(entry, "atom:published", ns)
            # Also try <updated> if <published> is missing
            if not published:
                published = _text_ns(entry, "atom:updated", ns)
            link_el = entry.find("atom:link", ns)
            url = ""
            if link_el is not None:
                url = link_el.get("href", "")
            if title:
                items.append({
                    "title": title,
                    "abstract": _strip_html(summary)[:2000],
                    "published": published,
                    "url": url,
                })

    return items


class RssSource(Source):
    name = "rss"
    label = "Tech News RSS"

    def fetch(self, config: dict) -> list[dict]:
        """Fetch recent items from all configured RSS/Atom feeds.

        config may contain:
          - max_per_feed: int (default 10) — items to keep per feed
          - days: int (default 7) — only keep items within this window
        """
        max_per_feed = int(config.get("max_per_feed", 10))
        days = int(config.get("days", 7))
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)

        all_items: list[dict] = []
        for label, url in FEEDS.items():
            try:
                req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw = resp.read()
                items = _parse_feed(raw)
                for item in items[:max_per_feed]:
                    pub = _parse_date(item["published"])
                    if pub is not None and pub < cutoff:
                        continue
                    id_basis = item["url"] or f"{item['title']}|{item['published']}"
                    item_id = hashlib.md5(id_basis.encode()).hexdigest()[:12]
                    all_items.append({
                        "id": item_id,
                        "source": "rss",
                        "title": item["title"],
                        "abstract": item["abstract"],
                        "published": pub.isoformat() if pub else item["published"],
                        "url": item["url"],
                        "category": FEED_CATEGORY_MAP.get(label, "general"),
                    })
                time.sleep(1)  # politeness between feeds
            except Exception as e:
                print(f"[rss] WARN {label}: {e}")
                continue

        print(f"[rss] fetched {len(all_items)} items from {len(FEEDS)} feeds")
        return all_items
