"""Tests for api/main.py using fastapi.testclient.TestClient against a
temp sqlite db. api.main.DB_PATH is monkeypatched per-test so nothing under
data/ is ever touched or required.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import api.main as api_main
import pipeline.db as db


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A TestClient wired to a freshly built, populated temp sqlite db."""
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(api_main, "DB_PATH", db_path)

    db.init_db(db_path)
    with db.conn_ctx(db_path) as conn:
        db.upsert_case(conn, {
            "id": "case-alpha",
            "title": "Solar Power Revival",
            "era": "1980s",
            "status": "stalled",
            "score": 80,
            "from": "energy",
            "unlocks": ["materials"],
            "blurb": "A stalled solar-power project.",
            "then": "back then",
            "blocker": "cost of silicon",
            "blockerType": "materials",
            "unlock": "cheap silicon",
            "now": "now text",
            "impact": [],
            "diff": [],
            "source_url": "https://example.com/a",
            "confidence": 0.7,
        })
        db.upsert_case(conn, {
            "id": "case-beta",
            "title": "Fusion Containment",
            "era": "1970s",
            "status": "stalled",
            "score": 40,
            "from": "physics",
            "unlocks": [],
            "blurb": "A stalled fusion project.",
            "then": "then",
            "blocker": "magnetic confinement",
            "blockerType": "compute",
            "unlock": "",
            "now": "",
            "impact": [],
            "diff": [],
            "source_url": "",
            "confidence": 0.5,
        })
        db.upsert_paper(conn, {
            "id": "arxiv:1234.5678",
            "title": "A Paper",
            "abstract": "abstract",
            "source": "arxiv",
            "url": "https://arxiv.org/abs/1234.5678",
            "published": "2026-01-01",
        })
        db.upsert_signal(
            conn,
            {
                "caseId": "case-alpha",
                "headline": "New capability found",
                "delta": 5,
                "date": "JUN 13",
                "provenance": "pipeline",
                "scores": {"judge": 0.8, "extraction_confidence": 0.6},
                "match_source": "taxonomy",
                "sources": [],
            },
            paper_id="arxiv:1234.5678",
        )
        db.upsert_signal(
            conn,
            {
                "caseId": "case-alpha",
                "headline": "A seed signal",
                "provenance": "seed",
                "scores": {},
                "sources": [],
            },
            paper_id=None,
        )
        db.start_run(conn, "dry-run")

    return TestClient(api_main.app)


@pytest.fixture
def client_no_db(tmp_path, monkeypatch):
    """A TestClient pointed at a db path that does not exist."""
    monkeypatch.setattr(api_main, "DB_PATH", tmp_path / "missing.db")
    return TestClient(api_main.app)


# --------------------------------------------------------------------------- #
# /health
# --------------------------------------------------------------------------- #

class TestHealth:
    def test_health_with_db_present(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"
        assert body["db_exists"] is True

    def test_health_without_db(self, client_no_db):
        r = client_no_db.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "degraded"
        assert body["db_exists"] is False


# --------------------------------------------------------------------------- #
# /stats
# --------------------------------------------------------------------------- #

class TestStats:
    def test_stats_counts(self, client):
        r = client.get("/stats")
        assert r.status_code == 200
        body = r.json()
        assert body["cases"] == 2
        assert body["papers"] == 1
        assert body["signals"] == 2

    def test_stats_503_without_db(self, client_no_db):
        r = client_no_db.get("/stats")
        assert r.status_code == 503


# --------------------------------------------------------------------------- #
# /cases pagination + filters
# --------------------------------------------------------------------------- #

class TestCasesPagination:
    def test_first_page(self, client):
        r = client.get("/cases", params={"page": 1, "per_page": 1})
        assert r.status_code == 200
        body = r.json()
        assert len(body["items"]) == 1
        assert body["total"] == 2
        assert body["pages"] == 2

    def test_last_page(self, client):
        r = client.get("/cases", params={"page": 2, "per_page": 1})
        assert r.status_code == 200
        body = r.json()
        assert len(body["items"]) == 1

    def test_page_beyond_range_returns_empty(self, client):
        r = client.get("/cases", params={"page": 99, "per_page": 1})
        assert r.status_code == 200
        body = r.json()
        assert body["items"] == []
        assert body["pages"] == 2

    def test_per_page_out_of_range_is_422(self, client):
        r = client.get("/cases", params={"per_page": 0})
        assert r.status_code == 422
        r = client.get("/cases", params={"per_page": 201})
        assert r.status_code == 422

    def test_page_must_be_ge_1(self, client):
        r = client.get("/cases", params={"page": 0})
        assert r.status_code == 422

    def test_field_and_blocker_type_filters(self, client):
        r = client.get("/cases", params={"field": "energy"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["id"] == "case-alpha"

        r = client.get("/cases", params={"blocker_type": "compute"})
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["id"] == "case-beta"

    def test_min_score_filter(self, client):
        r = client.get("/cases", params={"min_score": 50})
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["id"] == "case-alpha"


class TestCasesGetById:
    def test_get_existing_case(self, client):
        r = client.get("/cases/case-alpha")
        assert r.status_code == 200
        body = r.json()
        assert body["id"] == "case-alpha"
        assert "signals" in body
        assert len(body["signals"]) == 2

    def test_get_unknown_case_404(self, client):
        r = client.get("/cases/does-not-exist")
        assert r.status_code == 404


# --------------------------------------------------------------------------- #
# /cases?q=... — FTS5 crash regression tests
# --------------------------------------------------------------------------- #

class TestCasesSearch:
    @pytest.mark.parametrize("q", [
        "solar-power",
        "AND",
        "NEAR(",
        "*",
        "a OR",
        '"unterminated',
        "-negated",
        "column:value",
    ])
    def test_search_strings_never_500(self, client, q):
        r = client.get("/cases", params={"q": q})
        assert r.status_code != 500
        assert r.status_code in (200, 400)

    def test_search_matches_expected_case(self, client):
        r = client.get("/cases", params={"q": "solar"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["id"] == "case-alpha"

    def test_search_no_match_returns_empty(self, client):
        r = client.get("/cases", params={"q": "zzz_no_such_token_zzz"})
        assert r.status_code == 200
        body = r.json()
        assert body["items"] == []
        assert body["total"] == 0


# --------------------------------------------------------------------------- #
# /signals filters
# --------------------------------------------------------------------------- #

class TestSignals:
    def test_filter_by_case_id(self, client):
        r = client.get("/signals", params={"case_id": "case-alpha"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 2

    def test_filter_by_provenance(self, client):
        r = client.get("/signals", params={"provenance": "seed"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["headline"] == "A seed signal"

    def test_filter_by_min_score(self, client):
        r = client.get("/signals", params={"min_score": 0.5})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["headline"] == "New capability found"

    def test_filter_by_match_source(self, client):
        r = client.get("/signals", params={"match_source": "taxonomy"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1


# --------------------------------------------------------------------------- #
# /runs
# --------------------------------------------------------------------------- #

class TestRuns:
    def test_runs_default(self, client):
        r = client.get("/runs")
        assert r.status_code == 200
        body = r.json()
        assert len(body["items"]) == 1

    def test_runs_limit_bounds(self, client):
        r = client.get("/runs", params={"limit": 0})
        assert r.status_code == 422
        r = client.get("/runs", params={"limit": 101})
        assert r.status_code == 422
        r = client.get("/runs", params={"limit": 100})
        assert r.status_code == 200
