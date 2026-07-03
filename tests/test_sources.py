"""Tests for pipeline/sources/*.py — no network, mocked urllib responses."""
from __future__ import annotations

import json
import urllib.error

import pytest

import pipeline.sources.arxiv_source as arxiv_mod
import pipeline.sources.github_archived_source as gha_mod
import pipeline.sources.rss_source as rss_mod
import pipeline.sources.semantic_scholar_source as ss_mod


class _FakeResponse:
    """Minimal context-manager stand-in for urllib.request.urlopen()'s result."""

    def __init__(self, data: bytes):
        self._data = data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self._data


def _json_response(obj) -> _FakeResponse:
    return _FakeResponse(json.dumps(obj).encode())


# --------------------------------------------------------------------------- #
# semantic_scholar_source
# --------------------------------------------------------------------------- #

class TestSemanticScholarSource:
    def test_null_external_ids_does_not_crash_and_skips_paper(self, monkeypatch):
        """Regression test: 'externalIds': null (not merely absent) used to
        raise AttributeError inside the per-paper loop, which propagated out
        of fetch() and wiped every paper accumulated so far."""
        monkeypatch.setattr(ss_mod.time, "sleep", lambda s: None)

        good_paper = {
            "paperId": "abc123",
            "title": "A Good Paper",
            "abstract": "Some abstract text.",
            "publicationDate": "2024-01-01",
            "url": "https://example.invalid/abc123",
            "externalIds": {"DOI": "10.1/xyz"},
        }
        null_ext_ids_paper = {
            "paperId": None,
            "title": "No IDs Paper",
            "abstract": "Some abstract text.",
            "publicationDate": "2024-01-01",
            "url": "https://example.invalid/none",
            "externalIds": None,  # <-- key present, value is JSON null
        }

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            call_count[0] += 1
            # Only serve real data on the very first call; subsequent search
            # terms return an empty result set so we don't need thousands of
            # fixture papers for the ~40 configured search terms.
            if call_count[0] == 1:
                return _json_response({"data": [null_ext_ids_paper, good_paper]})
            return _json_response({"data": []})

        monkeypatch.setattr(ss_mod.urllib.request, "urlopen", fake_urlopen)

        source = ss_mod.SemanticScholarSource()
        papers = source.fetch({"max_results": 5, "years_back": 1})

        # The good paper must survive; the null-externalIds paper (no usable
        # id) is skipped, not a crash that drops the whole batch.
        assert len(papers) == 1
        assert papers[0]["id"] == "abc123"
        assert papers[0]["title"] == "A Good Paper"

    def test_malformed_paper_record_does_not_abort_batch(self, monkeypatch):
        """A single non-dict/malformed paper in the results list should be
        skipped via the narrow per-paper try/except, not crash fetch()."""
        monkeypatch.setattr(ss_mod.time, "sleep", lambda s: None)

        good_paper = {
            "paperId": "def456",
            "title": "Another Good Paper",
            "abstract": "abstract",
            "publicationDate": "2024-02-02",
            "url": "https://example.invalid/def456",
            "externalIds": {"DOI": "10.1/abc"},
        }

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            call_count[0] += 1
            if call_count[0] == 1:
                # None is not a dict — paper.get(...) raises AttributeError.
                return _json_response({"data": [None, good_paper]})
            return _json_response({"data": []})

        monkeypatch.setattr(ss_mod.urllib.request, "urlopen", fake_urlopen)

        source = ss_mod.SemanticScholarSource()
        papers = source.fetch({"max_results": 5, "years_back": 1})

        assert len(papers) == 1
        assert papers[0]["id"] == "def456"

    def test_single_query_http_error_does_not_abort_other_queries(self, monkeypatch):
        """A single bad HTTP call for one search term should not prevent
        papers from later, successful search terms being returned."""
        monkeypatch.setattr(ss_mod.time, "sleep", lambda s: None)

        good_paper = {
            "paperId": "ghi789",
            "title": "Third Paper",
            "abstract": "abstract",
            "publicationDate": "2024-03-03",
            "url": "https://example.invalid/ghi789",
            "externalIds": {"DOI": "10.1/ghi"},
        }

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            call_count[0] += 1
            if call_count[0] == 1:
                raise urllib.error.URLError("boom")
            if call_count[0] == 2:
                return _json_response({"data": [good_paper]})
            return _json_response({"data": []})

        monkeypatch.setattr(ss_mod.urllib.request, "urlopen", fake_urlopen)

        source = ss_mod.SemanticScholarSource()
        papers = source.fetch({"max_results": 5, "years_back": 1})

        assert len(papers) == 1
        assert papers[0]["id"] == "ghi789"

    def test_rate_limit_429_stops_remaining_queries(self, monkeypatch):
        """A Semantic Scholar rate-limit response (HTTP 429/403) will fail
        identically for every remaining (blocker_class, search_term) query
        in the same fetch() call, so it should break out of both the terms
        loop and the blocker-class loop early instead of sleeping+retrying
        through all ~40 of them — mirrors github_archived_source's fix."""
        monkeypatch.setattr(ss_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(ss_mod, "SEARCH_TERMS", {
            "energy.density": ["term one", "term two"],
            "compute.cost": ["term three"],
        })

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            call_count[0] += 1
            raise urllib.error.HTTPError(
                req.full_url, 429, "rate limited",
                {"Retry-After": "60"}, None,
            )

        monkeypatch.setattr(ss_mod.urllib.request, "urlopen", fake_urlopen)

        source = ss_mod.SemanticScholarSource()
        papers = source.fetch({"max_results": 5, "years_back": 1})

        assert papers == []
        # Must stop after the first rate-limited query, not retry all 3.
        assert call_count[0] == 1


# --------------------------------------------------------------------------- #
# rss_source — _parse_date
# --------------------------------------------------------------------------- #

class TestRssParseDate:
    def test_rfc_2822(self):
        dt = rss_mod._parse_date("Mon, 01 Jan 2024 12:00:00 +0000")
        assert dt is not None
        assert dt.year == 2024 and dt.month == 1 and dt.day == 1

    def test_iso8601_with_timezone(self):
        dt = rss_mod._parse_date("2024-01-01T12:00:00+00:00")
        assert dt is not None
        assert dt.year == 2024

    def test_iso8601_z_suffix(self):
        dt = rss_mod._parse_date("2024-01-01T12:00:00Z")
        assert dt is not None
        assert dt.tzinfo is not None

    def test_plain_iso_date(self):
        dt = rss_mod._parse_date("2024-01-01")
        assert dt is not None
        assert dt.year == 2024 and dt.month == 1 and dt.day == 1

    def test_empty_string_returns_none(self):
        assert rss_mod._parse_date("") is None

    def test_unparsable_returns_none(self):
        assert rss_mod._parse_date("not a date at all") is None


# --------------------------------------------------------------------------- #
# rss_source — _parse_feed
# --------------------------------------------------------------------------- #

class TestRssParseFeed:
    def test_rss_items_parsed(self):
        xml = b"""<?xml version="1.0"?>
        <rss><channel>
          <item>
            <title>Item One</title>
            <description>Desc one</description>
            <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
            <link>https://example.invalid/1</link>
          </item>
          <item>
            <title>Item Two</title>
            <description>Desc two</description>
            <pubDate>Tue, 02 Jan 2024 12:00:00 +0000</pubDate>
            <link>https://example.invalid/2</link>
          </item>
        </channel></rss>"""
        items = rss_mod._parse_feed(xml)
        assert len(items) == 2
        assert items[0]["title"] == "Item One"
        assert items[0]["url"] == "https://example.invalid/1"

    def test_atom_entries_used_as_fallback(self):
        xml = b"""<?xml version="1.0"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>Atom Item</title>
            <summary>Atom summary</summary>
            <published>2024-01-01T12:00:00Z</published>
            <link href="https://example.invalid/atom1"/>
          </entry>
        </feed>"""
        items = rss_mod._parse_feed(xml)
        assert len(items) == 1
        assert items[0]["title"] == "Atom Item"
        assert items[0]["url"] == "https://example.invalid/atom1"

    def test_atom_updated_used_when_published_missing(self):
        xml = b"""<?xml version="1.0"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>Atom Item</title>
            <summary>Atom summary</summary>
            <updated>2024-02-02T12:00:00Z</updated>
            <link href="https://example.invalid/atom2"/>
          </entry>
        </feed>"""
        items = rss_mod._parse_feed(xml)
        assert len(items) == 1
        assert items[0]["published"] == "2024-02-02T12:00:00Z"

    def test_malformed_xml_returns_empty_list_not_raise(self):
        assert rss_mod._parse_feed(b"<rss><channel><item><title>oops") == []

    def test_rss_items_preferred_over_atom_when_present(self):
        xml = b"""<?xml version="1.0"?>
        <rss><channel>
          <item><title>RSS Item</title><description>d</description>
          <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
          <link>https://example.invalid/rss1</link></item>
        </channel></rss>"""
        items = rss_mod._parse_feed(xml)
        assert len(items) == 1
        assert items[0]["title"] == "RSS Item"


# --------------------------------------------------------------------------- #
# rss_source — fetch() end-to-end (mocked urlopen)
# --------------------------------------------------------------------------- #

class TestRssFetch:
    def test_link_less_items_get_distinct_ids(self, monkeypatch):
        """Regression test: items with no <link> used to all hash to the
        same md5("") id, so only the first ever link-less item across all
        feeds/runs survived cross-source dedupe in ingest.py. They must now
        get distinct ids derived from title+published."""
        monkeypatch.setattr(rss_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(rss_mod, "FEEDS", {"Fake Feed": "https://example.invalid/feed"})
        monkeypatch.setattr(rss_mod, "FEED_CATEGORY_MAP", {"Fake Feed": "general"})

        xml = b"""<?xml version="1.0"?>
        <rss><channel>
          <item>
            <title>Link-less Item A</title>
            <description>desc a</description>
            <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
          </item>
          <item>
            <title>Link-less Item B</title>
            <description>desc b</description>
            <pubDate>Tue, 02 Jan 2024 12:00:00 +0000</pubDate>
          </item>
        </channel></rss>"""

        def fake_urlopen(req, timeout=30):
            return _FakeResponse(xml)

        monkeypatch.setattr(rss_mod.urllib.request, "urlopen", fake_urlopen)

        source = rss_mod.RssSource()
        items = source.fetch({"max_per_feed": 10, "days": 3650})

        assert len(items) == 2
        ids = {it["id"] for it in items}
        assert len(ids) == 2, "link-less items must not collide on the same id"

    def test_single_feed_failure_does_not_abort_other_feeds(self, monkeypatch):
        monkeypatch.setattr(rss_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(rss_mod, "FEEDS", {
            "Bad Feed": "https://example.invalid/bad",
            "Good Feed": "https://example.invalid/good",
        })
        monkeypatch.setattr(rss_mod, "FEED_CATEGORY_MAP", {"Bad Feed": "general", "Good Feed": "general"})

        good_xml = b"""<?xml version="1.0"?>
        <rss><channel>
          <item>
            <title>Good Item</title>
            <description>desc</description>
            <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
            <link>https://example.invalid/good1</link>
          </item>
        </channel></rss>"""

        def fake_urlopen(req, timeout=30):
            if "bad" in req.full_url:
                raise urllib.error.URLError("boom")
            return _FakeResponse(good_xml)

        monkeypatch.setattr(rss_mod.urllib.request, "urlopen", fake_urlopen)

        source = rss_mod.RssSource()
        items = source.fetch({"max_per_feed": 10, "days": 3650})

        assert len(items) == 1
        assert items[0]["title"] == "Good Item"


# --------------------------------------------------------------------------- #
# github_archived_source
# --------------------------------------------------------------------------- #

class TestGithubArchivedSource:
    def test_null_language_maps_to_unknown_category(self, monkeypatch):
        monkeypatch.setattr(gha_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(gha_mod, "SEARCH_QUERIES", ["archived:true topic:hardware"])

        repo = {
            "id": 1,
            "full_name": "someone/some-repo",
            "description": "A CAD project",
            "language": None,  # GitHub returns explicit null for no primary language
            "pushed_at": "2021-01-01T00:00:00Z",
            "html_url": "https://example.invalid/someone/some-repo",
        }

        def fake_urlopen(req, timeout=30):
            if "readme" in req.full_url:
                raise urllib.error.HTTPError(req.full_url, 404, "not found", {}, None)
            return _json_response({"items": [repo]})

        monkeypatch.setattr(gha_mod.urllib.request, "urlopen", fake_urlopen)

        source = gha_mod.GitHubArchivedSource()
        repos = source.fetch({"per_page": 5, "max_results": 5})

        assert len(repos) == 1
        assert repos[0]["category"] == "archived:unknown"

    def test_single_query_failure_does_not_abort_other_queries(self, monkeypatch):
        monkeypatch.setattr(gha_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(gha_mod, "SEARCH_QUERIES", [
            "archived:true topic:hardware",
            "archived:true topic:cad",
        ])

        good_repo = {
            "id": 2,
            "full_name": "someone/good-repo",
            "description": "desc",
            "language": "C++",
            "pushed_at": "2021-01-01T00:00:00Z",
            "html_url": "https://example.invalid/someone/good-repo",
        }

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            if "readme" in req.full_url:
                raise urllib.error.HTTPError(req.full_url, 404, "not found", {}, None)
            call_count[0] += 1
            if call_count[0] == 1:
                raise urllib.error.URLError("boom")
            return _json_response({"items": [good_repo]})

        monkeypatch.setattr(gha_mod.urllib.request, "urlopen", fake_urlopen)

        source = gha_mod.GitHubArchivedSource()
        repos = source.fetch({"per_page": 5, "max_results": 5})

        assert len(repos) == 1
        assert repos[0]["title"] == "someone/good-repo"

    def test_rate_limit_403_stops_remaining_queries(self, monkeypatch):
        """A GitHub rate-limit response (HTTP 403/429) will fail identically
        for every remaining query in the same run, so fetch() should break out
        early instead of sleeping+retrying through all of them."""
        monkeypatch.setattr(gha_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(gha_mod, "SEARCH_QUERIES", [
            "archived:true topic:hardware",
            "archived:true topic:cad",
            "archived:true topic:3d-printing",
        ])

        search_call_count = [0]

        def fake_urlopen(req, timeout=30):
            if "readme" in req.full_url:
                raise urllib.error.HTTPError(req.full_url, 404, "not found", {}, None)
            search_call_count[0] += 1
            raise urllib.error.HTTPError(
                req.full_url, 403, "rate limited",
                {"X-RateLimit-Remaining": "0"}, None,
            )

        monkeypatch.setattr(gha_mod.urllib.request, "urlopen", fake_urlopen)

        source = gha_mod.GitHubArchivedSource()
        repos = source.fetch({"per_page": 5, "max_results": 5})

        assert repos == []
        # Must stop after the first rate-limited query, not retry all 3.
        assert search_call_count[0] == 1

    def test_generic_url_error_still_continues_to_next_query(self, monkeypatch):
        """Preserve existing tolerance: a one-off transient (non-rate-limit)
        error must not abort the whole fetch()."""
        monkeypatch.setattr(gha_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(gha_mod, "SEARCH_QUERIES", [
            "archived:true topic:hardware",
            "archived:true topic:cad",
            "archived:true topic:3d-printing",
        ])

        good_repo = {
            "id": 3,
            "full_name": "someone/another-good-repo",
            "description": "desc",
            "language": "Python",
            "pushed_at": "2021-01-01T00:00:00Z",
            "html_url": "https://example.invalid/someone/another-good-repo",
        }

        search_call_count = [0]

        def fake_urlopen(req, timeout=30):
            if "readme" in req.full_url:
                raise urllib.error.HTTPError(req.full_url, 404, "not found", {}, None)
            search_call_count[0] += 1
            if search_call_count[0] == 1:
                raise urllib.error.URLError("boom")
            return _json_response({"items": [good_repo]})

        monkeypatch.setattr(gha_mod.urllib.request, "urlopen", fake_urlopen)

        source = gha_mod.GitHubArchivedSource()
        repos = source.fetch({"per_page": 5, "max_results": 5})

        # All 3 queries attempted — generic errors don't cut the loop short.
        assert search_call_count[0] == 3
        assert len(repos) >= 1


# --------------------------------------------------------------------------- #
# arxiv_source
# --------------------------------------------------------------------------- #

class TestArxivSource:
    def test_single_category_failure_does_not_abort_other_categories(self, monkeypatch):
        monkeypatch.setattr(arxiv_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(arxiv_mod, "_load_taxonomy", lambda: {
            "arxiv_categories": {"cs.AI": "Computing & AI", "cond-mat.mtrl-sci": "Materials & Chem"},
        })

        good_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <id>http://arxiv.org/abs/1234.5678v1</id>
            <title>A Good Paper</title>
            <summary>An abstract.</summary>
            <published>2024-01-01T00:00:00Z</published>
          </entry>
        </feed>"""

        call_count = [0]

        def fake_urlopen(req, timeout=30):
            call_count[0] += 1
            if call_count[0] == 1:
                raise urllib.error.URLError("boom")
            return _FakeResponse(good_xml)

        monkeypatch.setattr(arxiv_mod.urllib.request, "urlopen", fake_urlopen)

        source = arxiv_mod.ArxivSource()
        papers = source.fetch({"max_per_cat": 5})

        assert len(papers) == 1
        assert papers[0]["title"] == "A Good Paper"
        # Version suffix must be stripped so a later revision (v2, v3, ...)
        # of the same paper maps to the same canonical dedupe id.
        assert papers[0]["id"] == "1234.5678"

    def test_version_suffix_stripped_so_revisions_share_canonical_id(self, monkeypatch):
        """A revised paper (v2) indexed inside the same --days window as its
        v1 entry must produce the SAME id, so ingest.py's seen_ids.json
        cross-source dedupe treats it as already-seen instead of re-running
        paid gate+extract LLM calls for a substantively duplicate paper."""
        monkeypatch.setattr(arxiv_mod.time, "sleep", lambda s: None)
        monkeypatch.setattr(arxiv_mod, "_load_taxonomy", lambda: {
            "arxiv_categories": {"cs.AI": "Computing & AI"},
        })

        xml_v1_then_v2 = b"""<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <id>http://arxiv.org/abs/2301.12345v1</id>
            <title>Original Version</title>
            <summary>An abstract.</summary>
            <published>2023-01-01T00:00:00Z</published>
          </entry>
          <entry>
            <id>http://arxiv.org/abs/2301.12345v2</id>
            <title>Revised Version</title>
            <summary>An abstract.</summary>
            <published>2023-01-05T00:00:00Z</published>
          </entry>
        </feed>"""

        def fake_urlopen(req, timeout=30):
            return _FakeResponse(xml_v1_then_v2)

        monkeypatch.setattr(arxiv_mod.urllib.request, "urlopen", fake_urlopen)

        source = arxiv_mod.ArxivSource()
        papers = source.fetch({"max_per_cat": 5})

        assert len(papers) == 2
        assert papers[0]["id"] == "2301.12345"
        assert papers[1]["id"] == "2301.12345"

    def test_old_style_id_without_version_suffix_untouched(self, monkeypatch):
        """Old-style arXiv ids (e.g. 'hep-th/9901001') have no trailing 'vN'
        and must be left exactly as-is — only a genuine version suffix is
        stripped."""
        assert arxiv_mod._canonical_id("hep-th/9901001") == "hep-th/9901001"
        assert arxiv_mod._canonical_id("2301.12345v2") == "2301.12345"
        assert arxiv_mod._canonical_id("2301.12345v10") == "2301.12345"
        assert arxiv_mod._canonical_id("2301.12345") == "2301.12345"
