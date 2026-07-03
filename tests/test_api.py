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

    def test_oversized_page_is_422_not_500(self, client):
        """Regression test: page=10**30 used to raise an unhandled
        OverflowError ("Python int too large to convert to SQLite INTEGER")
        from inside the endpoint (offset = (page - 1) * per_page passed
        straight to sqlite3), which was not caught by the FTS-only
        `except sqlite3.OperationalError` and propagated as a raw 500.
        """
        r = client.get("/cases", params={"page": 10**30})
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


class TestCasesMinedSchemaFieldFilter:
    """Regression: mined-schema cases (field/why_stalled/impactScore/stalled,
    no from/blurb) used to be upserted with a NULL from_field and blank blurb,
    so GET /cases?field=... silently excluded them even though they have a
    valid, matching field value, and description text came back blank.
    """

    @pytest.fixture
    def client_mined(self, tmp_path, monkeypatch):
        db_path = tmp_path / "test_mined.db"
        monkeypatch.setattr(api_main, "DB_PATH", db_path)
        db.init_db(db_path)
        with db.conn_ctx(db_path) as conn:
            db.upsert_case(conn, {
                "id": "case-mined",
                "title": "A mined case",
                "stalled": "2010s",
                "field": "Energy",
                "impactScore": 88,
                "why_stalled": "Stalled due to a scaling blocker.",
            })
        return TestClient(api_main.app)

    def test_field_filter_finds_mined_schema_case(self, client_mined):
        r = client_mined.get("/cases", params={"field": "Energy"})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert body["items"][0]["id"] == "case-mined"

    def test_mined_schema_case_serves_populated_description(self, client_mined):
        r = client_mined.get("/cases/case-mined")
        assert r.status_code == 200
        body = r.json()
        assert body["from"] == "Energy"
        assert body["blurb"] == "Stalled due to a scaling blocker."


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

    def test_embedded_signal_shape_matches_signals_endpoint(self, client):
        """Signals embedded in GET /cases/{id} must be reshaped identically to
        the objects returned by GET /signals (same keys, no leftover raw DB
        column names)."""
        case_body = client.get("/cases/case-alpha").json()
        assert len(case_body["signals"]) > 0
        embedded = case_body["signals"][0]

        list_body = client.get("/signals", params={"case_id": "case-alpha"}).json()
        assert len(list_body["items"]) > 0
        listed = list_body["items"][0]

        # /signals additionally denormalizes case_title/blocker_type via its
        # JOIN on cases, which /cases/{id} doesn't need (the parent object
        # already has that data) -- so compare the reshaped signal keys
        # rather than requiring an exact key-set match.
        assert set(embedded.keys()) - {"case_title", "blocker_type"} == set(listed.keys()) - {
            "case_title",
            "blocker_type",
        }
        assert "caseId" in embedded
        assert "scores" in embedded
        assert "judge" in embedded["scores"]
        assert "extraction_confidence" in embedded["scores"]
        assert "date" in embedded
        assert "taxonomy" in embedded
        assert "sources" in embedded

        # No leftover raw DB column names on either shape.
        for leftover in ("case_id", "date_label", "judge_score", "taxonomy_json", "sources_json"):
            assert leftover not in embedded
            assert leftover not in listed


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


class TestCasesSearchCombinedWithFilters:
    """Regression tests: q combined with field/blocker_type/min_score used to
    compute `total` from the raw (unfiltered) FTS match count, and to apply
    LIMIT/OFFSET on that raw FTS-ranked window *before* the field/blocker_type/
    min_score filters were applied to the final row fetch. A case that truly
    matches q AND the filter, but whose FTS rank placed it outside the current
    per_page window of *all* q-matches, was silently dropped from every page
    while `total` still reported the (wrong, unfiltered) count.

    To make the buried case deterministic regardless of BM25 tie-breaking
    details, the "noise" cases repeat the matched token many times (higher
    term frequency -> better/lower bm25 -> ranked first), while the single
    true target mentions the token only once (worst rank -> sorts last).
    """

    N_NOISE = 12
    TOKEN = "quasar"

    @pytest.fixture
    def client_buried_match(self, tmp_path, monkeypatch):
        db_path = tmp_path / "test_buried.db"
        monkeypatch.setattr(api_main, "DB_PATH", db_path)
        db.init_db(db_path)
        with db.conn_ctx(db_path) as conn:
            for i in range(self.N_NOISE):
                db.upsert_case(conn, {
                    "id": f"case-noise-{i:03d}",
                    "title": "Noise Case",
                    "era": "2000s",
                    "status": "stalled",
                    "score": 10,
                    "from": "physics",
                    "unlocks": [],
                    "blurb": f"{self.TOKEN} " * 20,  # high term freq -> ranks first
                    "then": "then",
                    "blocker": "some blocker",
                    "blockerType": "compute",
                    "unlock": "",
                    "now": "",
                    "impact": [],
                    "diff": [],
                    "source_url": "",
                    "confidence": 0.5,
                })
            # The single true match for field/blocker_type/min_score filters,
            # with only one occurrence of the token -> worst rank, buried
            # behind every noise case.
            db.upsert_case(conn, {
                "id": "case-target",
                "title": "Target Case",
                "era": "1990s",
                "status": "stalled",
                "score": 99,
                "from": "energy",
                "unlocks": [],
                "blurb": f"a passing {self.TOKEN} mention",
                "then": "then",
                "blocker": "cost",
                "blockerType": "materials",
                "unlock": "",
                "now": "",
                "impact": [],
                "diff": [],
                "source_url": "",
                "confidence": 0.9,
            })
        return TestClient(api_main.app)

    def test_q_plus_field_total_reflects_filtered_count(self, client_buried_match):
        r = client_buried_match.get(
            "/cases", params={"q": self.TOKEN, "field": "energy", "per_page": 5}
        )
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert [item["id"] for item in body["items"]] == ["case-target"]

    def test_q_plus_blocker_type_total_reflects_filtered_count(self, client_buried_match):
        r = client_buried_match.get(
            "/cases", params={"q": self.TOKEN, "blocker_type": "materials", "per_page": 5}
        )
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert [item["id"] for item in body["items"]] == ["case-target"]

    def test_q_plus_min_score_total_reflects_filtered_count(self, client_buried_match):
        r = client_buried_match.get(
            "/cases", params={"q": self.TOKEN, "min_score": 50, "per_page": 5}
        )
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == 1
        assert [item["id"] for item in body["items"]] == ["case-target"]

    def test_buried_match_not_lost_across_any_page(self, client_buried_match):
        """Even without knowing the exact rank tie-break, the truly-matching
        case must show up somewhere once field is applied -- never silently
        dropped from every page."""
        found = []
        for page in range(1, 6):
            r = client_buried_match.get(
                "/cases",
                params={"q": self.TOKEN, "field": "energy", "per_page": 3, "page": page},
            )
            assert r.status_code == 200
            body = r.json()
            found.extend(item["id"] for item in body["items"])
            if not body["items"]:
                break
        assert "case-target" in found


class TestCasesSearchPaginationBeyondFtsCap:
    """Regression test: a search term matching >1000 cases must report the
    true total (not capped at 1000) and still return correct results for
    pages beyond the old flat 1000-row FTS grab."""

    N_MATCHING = 1050

    @pytest.fixture
    def client_many_matches(self, tmp_path, monkeypatch):
        db_path = tmp_path / "test_many.db"
        monkeypatch.setattr(api_main, "DB_PATH", db_path)
        db.init_db(db_path)
        with db.conn_ctx(db_path) as conn:
            for i in range(self.N_MATCHING):
                db.upsert_case(conn, {
                    "id": f"case-many-{i:05d}",
                    "title": f"Common Token Case {i}",
                    "era": "2000s",
                    "status": "stalled",
                    "score": i,  # distinct scores -> deterministic ORDER BY c.score DESC, c.id
                    "from": "physics",
                    "unlocks": [],
                    "blurb": "commontoken blurb text",
                    "then": "then",
                    "blocker": "some blocker",
                    "blockerType": "compute",
                    "unlock": "",
                    "now": "",
                    "impact": [],
                    "diff": [],
                    "source_url": "",
                    "confidence": 0.5,
                })
        return TestClient(api_main.app)

    def test_total_reflects_true_count_beyond_1000(self, client_many_matches):
        r = client_many_matches.get("/cases", params={"q": "commontoken", "per_page": 50})
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == self.N_MATCHING

    def test_page_beyond_position_1000_returns_correct_results(self, client_many_matches):
        # per_page=50 -> page 21 covers offset 1000-1049, entirely beyond the
        # old flat LIMIT 1000 FTS cap.
        r = client_many_matches.get(
            "/cases", params={"q": "commontoken", "per_page": 50, "page": 21}
        )
        assert r.status_code == 200
        body = r.json()
        assert body["total"] == self.N_MATCHING
        assert len(body["items"]) == 50
        assert all(item["id"].startswith("case-many-") for item in body["items"])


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

    def test_oversized_page_is_422_not_500(self, client):
        """Regression test: same OverflowError-through-offset shape as
        GET /cases, verified separately since list_signals() has its own
        `offset = (page - 1) * per_page` computation."""
        r = client.get("/signals", params={"page": 10**30})
        assert r.status_code == 422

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
