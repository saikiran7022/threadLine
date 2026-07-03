"""Tests for pipeline/build_site.py — the sole stage that produces the data
site/index.html actually renders. Uses only synthetic fixtures; never reads
the real (multi-MB) data/cases.json.
"""
from __future__ import annotations

import json

import pipeline.build_site as build_site


# Keys index.html's normalizeCase()/renderCards()/openCase() rely on that
# every case must retain (whether via the core bundle or its detail chunk).
# then/unlock/now/diff/impact are legitimately optional per case even in the
# real data/cases.json (openCase() renders those sections conditionally,
# defaulting to ''/[] — see normalizeCase()) so they are NOT required here;
# their round-trip is instead covered by
# test_curated_case_values_round_trip_through_core_and_detail below, which
# uses a fixture that populates them. A future schema change (e.g. the
# core/detail split itself) must update this list deliberately.
REQUIRED_CASE_KEYS = {"id", "title", "status", "unlocks", "blockerType"}
# era/from/score/blurb/blocker each have a mined-schema alternate name that
# normalizeCase() falls back to (see site/index.html) — every case must
# carry at least one of each pair.
REQUIRED_ALTS = [
    ("era", "stalled"),
    ("from", "field"),
    ("score", "impactScore"),
    ("blurb", "why_stalled"),
    ("blocker", "why_stalled"),
]


def _fixture_cases():
    return [
        {
            "id": "curated-1", "title": "Curated Case", "era": "1900s", "status": "revived",
            "score": 90, "from": "Energy", "unlocks": ["Transport"],
            "blurb": "A curated blurb.", "then": "Then text.", "blocker": "Blocker text.",
            "blockerType": "Energy density", "unlock": "Unlock text.", "now": "Now text.",
            "diff": [["dim", "then", "now"]], "impact": [["1x", "label"]],
            "source_url": "https://example.com/a", "source_page": 3,
        },
        {
            "id": "mined-1", "title": "Mined Case", "stalled": "1950s", "status": "motion",
            "impactScore": 55, "field": "Aerospace", "unlocks": ["Materials & Chem"],
            "why_stalled": "Mined why-stalled text.", "blockerType": "Material limits",
        },
    ]


def _fixture_data(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "cases.json").write_text(json.dumps(_fixture_cases()))
    (data_dir / "fields.json").write_text(json.dumps(["Energy", "Aerospace", "Transport", "Materials & Chem"]))
    (data_dir / "signals.json").write_text(json.dumps([
        {"date": "JUN 09", "channel": "paper", "headline": "A signal", "caseId": "curated-1", "delta": 3}
    ]))
    (data_dir / "capabilities.json").write_text(json.dumps({
        "Energy density": [["Transport", "Some capability", ["curated-1"]]]
    }))
    return data_dir


def _load_data_js(site_dir):
    text = (site_dir / "data.js").read_text()
    assert text.startswith("window.THREADLINE_DATA = ")
    body = text[len("window.THREADLINE_DATA = "):].rstrip("\n")
    assert body.endswith(";")
    return json.loads(body[:-1])


def _merged_case(payload, site_dir, case_id):
    """Merge a case's slim core entry with its detail chunk (mirrors the
    Object.assign() merge openCase() performs client-side in index.html)."""
    core = next(c for c in payload["cases"] if c["id"] == case_id)
    merged = dict(core)
    chunk_idx = core.get("_chunk")
    if chunk_idx is not None:
        chunk_path = site_dir / f"data-detail-{chunk_idx}.js"
        if chunk_path.exists():
            prefix = "Object.assign(window.THREADLINE_DETAILS = window.THREADLINE_DETAILS || {}, "
            text = chunk_path.read_text().strip()
            assert text.startswith(prefix)
            assert text.endswith(");")
            details_map = json.loads(text[len(prefix):-2])
            merged.update(details_map.get(case_id, {}))
    return merged


class TestBuildSiteOutput:
    def test_run_accepts_explicit_dirs_and_writes_data_js(self, tmp_path):
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)

        assert (site_dir / "data.js").exists()
        payload = _load_data_js(site_dir)
        assert payload["meta"]["schema_version"]
        assert payload["fields"] == ["Energy", "Aerospace", "Transport", "Materials & Chem"]
        assert len(payload["cases"]) == 2
        assert len(payload["signals"]) == 1
        assert payload["signals"][0]["headline"] == "A signal"
        assert payload["caps"] == {
            "Energy density": [["Transport", "Some capability", ["curated-1"]]]
        }

    def test_case_ids_and_order_round_trip(self, tmp_path):
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)

        assert [c["id"] for c in payload["cases"]] == ["curated-1", "mined-1"]

    def test_every_case_retains_required_keys_after_merging_detail_chunk(self, tmp_path):
        """Locks down the core/detail split: whatever normalizeCase()/
        renderCards()/openCase() need must be reachable either directly in
        the slim bundle or via the case's detail chunk."""
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)

        for case in payload["cases"]:
            merged = _merged_case(payload, site_dir, case["id"])
            missing = REQUIRED_CASE_KEYS - set(merged.keys())
            assert not missing, f"case {case['id']} missing required keys: {missing}"
            for primary, alt in REQUIRED_ALTS:
                assert primary in merged or alt in merged, (
                    f"case {case['id']} has neither '{primary}' nor its "
                    f"mined-schema alternate '{alt}'"
                )

    def test_curated_case_values_round_trip_through_core_and_detail(self, tmp_path):
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)
        merged = _merged_case(payload, site_dir, "curated-1")

        original = _fixture_cases()[0]
        for key, value in original.items():
            assert merged[key] == value

    def test_mined_case_values_round_trip(self, tmp_path):
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)
        merged = _merged_case(payload, site_dir, "mined-1")

        original = _fixture_cases()[1]
        for key, value in original.items():
            assert merged[key] == value

    def test_detail_chunks_written_and_counted_in_meta(self, tmp_path):
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()
        # Force a tiny chunk size so this fixture (2 cases) spans 2 chunks.
        original_size = build_site.DETAIL_CHUNK_SIZE
        build_site.DETAIL_CHUNK_SIZE = 1
        try:
            build_site.run(data_dir=data_dir, site_dir=site_dir)
        finally:
            build_site.DETAIL_CHUNK_SIZE = original_size

        payload = _load_data_js(site_dir)
        n_chunks = payload["meta"]["detailChunks"]
        assert n_chunks == 2
        for i in range(n_chunks):
            assert (site_dir / f"data-detail-{i}.js").exists()

        chunks = {c["id"]: c["_chunk"] for c in payload["cases"]}
        assert chunks["curated-1"] == 0
        assert chunks["mined-1"] == 1
        # mined-1 has no heavy detail fields at all, so its chunk file
        # should not carry an entry for it (nothing to merge in) — but the
        # file must still exist so the client's <script> injection never 404s.
        mined_chunk_path = site_dir / "data-detail-1.js"
        assert '"mined-1"' not in mined_chunk_path.read_text()

    def test_blocker_snippet_copied_into_core_for_curated_cases(self, tmp_path):
        """Regression test: `blocker` is detail-only, so renderCards()'s
        free-text search in site/index.html has nothing to match against
        for blocker-only search terms until a case's drawer has been opened
        (see openCase()'s Object.assign). A short `blockerSnippet` must ride
        along in the core bundle for every case that has a `blocker` field
        so search stays correct for the whole corpus from initial load."""
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)

        curated = next(c for c in payload["cases"] if c["id"] == "curated-1")
        assert curated["blockerSnippet"] == "Blocker text."
        # mined-1 has no `blocker` field (only `why_stalled`, already carried
        # in full in the core bundle) — no snippet should be manufactured.
        mined = next(c for c in payload["cases"] if c["id"] == "mined-1")
        assert "blockerSnippet" not in mined

    def test_blocker_snippet_truncated_to_snippet_len(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        long_blocker = "x" * 500
        cases = [{
            "id": "long-1", "title": "Long Blocker Case", "era": "2000s", "status": "stalled",
            "score": 10, "from": "Energy", "unlocks": [], "blurb": "b",
            "blocker": long_blocker, "blockerType": "Energy density",
        }]
        (data_dir / "cases.json").write_text(json.dumps(cases))
        (data_dir / "fields.json").write_text(json.dumps(["Energy"]))
        (data_dir / "signals.json").write_text(json.dumps([]))
        (data_dir / "capabilities.json").write_text(json.dumps({}))
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        payload = _load_data_js(site_dir)

        snippet = payload["cases"][0]["blockerSnippet"]
        assert snippet == long_blocker[:build_site.BLOCKER_SNIPPET_LEN]
        assert len(snippet) == build_site.BLOCKER_SNIPPET_LEN

    def test_default_data_and_site_dirs_used_when_omitted(self, tmp_path, monkeypatch):
        """run() with no args must still work (pipeline/run.py calls it bare)."""
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()
        monkeypatch.setattr(build_site, "DATA", data_dir)
        monkeypatch.setattr(build_site, "SITE", site_dir)

        build_site.run()

        assert (site_dir / "data.js").exists()
