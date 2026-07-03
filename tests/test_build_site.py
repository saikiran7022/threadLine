"""Tests for pipeline/build_site.py — the sole stage that produces the data
site/index.html actually renders. Uses only synthetic fixtures; never reads
the real (multi-MB) data/cases.json.
"""
from __future__ import annotations

import json

import pytest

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
    """Load data.js's payload and decode its row-encoded `cases` array back
    into plain per-case dicts (mirroring the zip index.html does right after
    reading `TL.cases` — see site/index.html), so the bulk of this test file
    can keep asserting against `case["field"]` without caring that the
    on-disk shape is now a positional array keyed by
    payload["meta"]["caseFields"] (see pipeline/build_site.py's
    CASE_ROW_FIELDS / _pack_detail_chunks()). Fields written as `null` for a
    given row (i.e. genuinely absent on the original case) are dropped
    rather than kept as an explicit None, so `"key" in case` checks below
    behave exactly as they did against the old omit-if-absent dict shape."""
    text = (site_dir / "data.js").read_text()
    assert text.startswith("window.THREADLINE_DATA = ")
    body = text[len("window.THREADLINE_DATA = "):].rstrip("\n")
    assert body.endswith(";")
    payload = json.loads(body[:-1])
    case_fields = payload["meta"]["caseFields"]
    payload["cases"] = [
        {f: v for f, v in zip(case_fields, row) if v is not None}
        for row in payload["cases"]
    ]
    return payload


def _load_raw_data_js(site_dir):
    """Like _load_data_js but returns the payload as actually written to
    disk, without decoding `cases` back into dicts — for tests that assert
    on the row-encoded wire shape itself."""
    text = (site_dir / "data.js").read_text()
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

    def test_cases_are_row_encoded_with_meta_case_fields(self, tmp_path):
        """Locks down the byte-savings optimization: `cases` in data.js must
        be an array of positional value arrays (not per-case objects with
        named keys, which repeat every key name/quote/colon across ~11k
        real cases), with the column order published once in
        payload['meta']['caseFields'] — see CASE_ROW_FIELDS /
        _pack_detail_chunks() in pipeline/build_site.py and the decode step
        right after `TL.cases` is read in site/index.html."""
        data_dir = _fixture_data(tmp_path)
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        build_site.run(data_dir=data_dir, site_dir=site_dir)
        raw_payload = _load_raw_data_js(site_dir)

        assert raw_payload["meta"]["caseFields"] == build_site.CASE_ROW_FIELDS
        assert all(isinstance(row, list) for row in raw_payload["cases"])
        id_idx = build_site.CASE_ROW_FIELDS.index("id")
        assert [row[id_idx] for row in raw_payload["cases"]] == ["curated-1", "mined-1"]
        # Fields absent on the original case are written as `null`, not
        # omitted — e.g. mined-1 has no `blocker` field, so no
        # `blockerSnippet` can be synthesized for it.
        snippet_idx = build_site.CASE_ROW_FIELDS.index("blockerSnippet")
        assert raw_payload["cases"][1][snippet_idx] is None
        assert raw_payload["cases"][0][snippet_idx] == "Blocker text."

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
        # Force a tiny byte budget so this fixture's single curated case with
        # heavy detail fields fills its own chunk before the next case (which
        # has no heavy detail fields at all) is considered.
        original_budget = build_site.DETAIL_CHUNK_BYTE_BUDGET
        build_site.DETAIL_CHUNK_BYTE_BUDGET = 1
        try:
            build_site.run(data_dir=data_dir, site_dir=site_dir)
        finally:
            build_site.DETAIL_CHUNK_BYTE_BUDGET = original_budget

        payload = _load_data_js(site_dir)
        n_chunks = payload["meta"]["detailChunks"]
        assert n_chunks == 1
        for i in range(n_chunks):
            assert (site_dir / f"data-detail-{i}.js").exists()

        chunks = {c["id"]: c["_chunk"] for c in payload["cases"]}
        # mined-1 has no heavy detail fields at all, so it never forces a new
        # chunk — it's simply tagged with whichever chunk is already open.
        assert chunks["curated-1"] == 0
        assert chunks["mined-1"] == 0
        # mined-1 has no heavy detail fields at all, so its chunk file
        # should not carry an entry for it (nothing to merge in) — but the
        # file must still exist so the client's <script> injection never 404s.
        chunk_path = site_dir / "data-detail-0.js"
        assert '"mined-1"' not in chunk_path.read_text()
        assert '"curated-1"' in chunk_path.read_text()

    def test_uneven_detail_sizes_stay_within_byte_budget(self, tmp_path):
        """Core regression test for the fixed-count chunking bug: build from
        a fixture with deliberately uneven per-case detail sizes (mostly
        small, a few large) and assert no generated data-detail-N.js exceeds
        a byte ceiling anywhere near the fixed-count scheme's real >30x
        chunk-size variance (~50KB vs ~1.58MB)."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        cases = []
        # Many terse, small-detail cases (mirrors the mined-schema tail of
        # the real corpus).
        for i in range(60):
            cases.append({
                "id": f"small-{i}", "title": f"Small {i}", "era": "2000s",
                "status": "stalled", "score": 1, "from": "Energy",
                "unlocks": [], "blurb": "b", "blockerType": "Energy density",
                "then": "x" * 200, "now": "y" * 200,
            })
        # A few text-rich cases (mirrors the curated seed cases).
        for i in range(5):
            cases.append({
                "id": f"rich-{i}", "title": f"Rich {i}", "era": "1900s",
                "status": "revived", "score": 90, "from": "Energy",
                "unlocks": ["Transport"], "blurb": "b", "blockerType": "Energy density",
                "then": "a" * 20_000, "blocker": "b" * 20_000, "unlock": "c" * 20_000,
                "now": "d" * 20_000, "diff": [["dim", "e" * 20_000, "f" * 20_000]],
                "impact": [["1x", "g" * 20_000]],
            })
        (data_dir / "cases.json").write_text(json.dumps(cases))
        (data_dir / "fields.json").write_text(json.dumps(["Energy", "Transport"]))
        (data_dir / "signals.json").write_text(json.dumps([]))
        (data_dir / "capabilities.json").write_text(json.dumps({}))
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        # Use a small-but-realistic budget so the test doesn't need MBs of
        # fixture data to exercise multiple chunks.
        original_budget = build_site.DETAIL_CHUNK_BYTE_BUDGET
        build_site.DETAIL_CHUNK_BYTE_BUDGET = 50_000
        try:
            build_site.run(data_dir=data_dir, site_dir=site_dir)
        finally:
            build_site.DETAIL_CHUNK_BYTE_BUDGET = original_budget

        payload = _load_data_js(site_dir)
        n_chunks = payload["meta"]["detailChunks"]
        assert n_chunks > 1  # the fixture must actually exercise multiple chunks

        # A single "rich" case's own serialized detail is ~120KB (6 fields x
        # 20KB), so an oversized solo chunk can legitimately exceed the 50KB
        # budget by roughly that much — but no chunk should approach the
        # >30x variance the fixed-count scheme produced. Cap generously at
        # budget + one oversized entry's worth of slack.
        ceiling = build_site.DETAIL_CHUNK_BYTE_BUDGET + 150_000
        sizes = []
        for i in range(n_chunks):
            size = (site_dir / f"data-detail-{i}.js").stat().st_size
            sizes.append(size)
            assert size <= ceiling, f"chunk {i} is {size} bytes, exceeds ceiling {ceiling}"
        # The small, packed-together chunks should be comfortably bounded by
        # the budget (with only wrapper-text overhead beyond it).
        small_chunk_sizes = [s for s in sizes if s < 100_000]
        assert small_chunk_sizes, "expected at least one chunk of only small cases"
        for s in small_chunk_sizes:
            assert s <= build_site.DETAIL_CHUNK_BYTE_BUDGET + 1_000

    def test_stale_higher_numbered_chunks_removed_when_corpus_shrinks(self, tmp_path):
        """If a prior build needed more chunks than the current one, the
        leftover higher-numbered data-detail-N.js files must be deleted, not
        left on disk as orphaned dead weight (see site/data-detail-22.js,
        which this bug produced for real in this repo)."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        def _write_cases(n, detail_len):
            cases = [{
                "id": f"c-{i}", "title": f"Case {i}", "era": "2000s",
                "status": "stalled", "score": 1, "from": "Energy",
                "unlocks": [], "blurb": "b", "blockerType": "Energy density",
                "then": "x" * detail_len,
            } for i in range(n)]
            (data_dir / "cases.json").write_text(json.dumps(cases))
            (data_dir / "fields.json").write_text(json.dumps(["Energy"]))
            (data_dir / "signals.json").write_text(json.dumps([]))
            (data_dir / "capabilities.json").write_text(json.dumps({}))

        original_budget = build_site.DETAIL_CHUNK_BYTE_BUDGET
        build_site.DETAIL_CHUNK_BYTE_BUDGET = 1_000
        try:
            # First build: enough large cases to need 3 chunks.
            _write_cases(6, 500)
            build_site.run(data_dir=data_dir, site_dir=site_dir)
            first_payload = _load_data_js(site_dir)
            first_n_chunks = first_payload["meta"]["detailChunks"]
            assert first_n_chunks >= 3
            for i in range(first_n_chunks):
                assert (site_dir / f"data-detail-{i}.js").exists()

            # Second build: corpus shrinks to a single small case (1 chunk).
            _write_cases(1, 10)
            build_site.run(data_dir=data_dir, site_dir=site_dir)
            second_payload = _load_data_js(site_dir)
            second_n_chunks = second_payload["meta"]["detailChunks"]
            assert second_n_chunks == 1
        finally:
            build_site.DETAIL_CHUNK_BYTE_BUDGET = original_budget

        # The stale higher-numbered chunk files from the first build must be
        # gone.
        for i in range(second_n_chunks, first_n_chunks):
            assert not (site_dir / f"data-detail-{i}.js").exists(), (
                f"stale data-detail-{i}.js should have been removed"
            )
        assert (site_dir / "data-detail-0.js").exists()

    def test_missing_case_id_raises_descriptive_error_not_keyerror(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        cases = [
            {"title": "No ID Case", "era": "2000s", "status": "stalled",
             "score": 1, "from": "Energy", "unlocks": [], "blurb": "b",
             "blockerType": "Energy density"},
        ]
        (data_dir / "cases.json").write_text(json.dumps(cases))
        (data_dir / "fields.json").write_text(json.dumps(["Energy"]))
        (data_dir / "signals.json").write_text(json.dumps([]))
        (data_dir / "capabilities.json").write_text(json.dumps({}))
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        with pytest.raises(ValueError, match="missing a non-empty string 'id'"):
            build_site.run(data_dir=data_dir, site_dir=site_dir)

    def test_duplicate_case_ids_raise_instead_of_cross_contaminating(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        cases = [
            {"id": "dup-1", "title": "First", "era": "2000s", "status": "stalled",
             "score": 1, "from": "Energy", "unlocks": [], "blurb": "b",
             "blockerType": "Energy density", "then": "first then text"},
            {"id": "dup-1", "title": "Second", "era": "2010s", "status": "motion",
             "score": 2, "from": "Energy", "unlocks": [], "blurb": "b2",
             "blockerType": "Energy density", "then": "second then text"},
        ]
        (data_dir / "cases.json").write_text(json.dumps(cases))
        (data_dir / "fields.json").write_text(json.dumps(["Energy"]))
        (data_dir / "signals.json").write_text(json.dumps([]))
        (data_dir / "capabilities.json").write_text(json.dumps({}))
        site_dir = tmp_path / "site"
        site_dir.mkdir()

        with pytest.raises(ValueError, match="duplicate case id"):
            build_site.run(data_dir=data_dir, site_dir=site_dir)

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
