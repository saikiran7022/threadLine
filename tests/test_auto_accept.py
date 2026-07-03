from __future__ import annotations

import json

import pytest

import pipeline.auto_accept as aa


def _candidate(**overrides) -> dict:
    rec = {
        "id": "widget",
        "title": "Widget Project",
        "era": "2010s",
        "status": "stalled",
        "score": 40,
        "from": "Energy",
        "unlocks": ["Computing & AI"],
        "blurb": "blurb",
        "then": "then",
        "blocker": "blocker",
        "blockerType": "Energy density",
        "unlock": "",
        "now": "",
        "impact": [],
        "diff": [],
        "source_url": "https://example.org/widget",
        "source_page": "Widget Project",
        "confidence": 0.8,
    }
    rec.update(overrides)
    return rec


class _FakeConn:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _setup(tmp_path, monkeypatch, candidates, cases=None):
    cases_path = tmp_path / "cases.json"
    cand_path = tmp_path / "case_candidates.json"
    ledger_path = tmp_path / "seen_case_pages.json"
    cases_path.write_text(json.dumps(cases or []))
    cand_path.write_text(json.dumps(candidates))
    ledger_path.write_text(json.dumps({}))
    monkeypatch.setattr(aa, "CASES", cases_path)
    monkeypatch.setattr(aa, "CANDIDATES", cand_path)
    monkeypatch.setattr(aa, "LEDGER", ledger_path)
    monkeypatch.setattr(aa, "build_site", type("B", (), {"run": staticmethod(lambda: None)}))

    # Avoid touching real SQLite; just record what would have been upserted.
    upserted: list[dict] = []
    monkeypatch.setattr(aa, "init_db", lambda: None)
    monkeypatch.setattr(aa, "conn_ctx", lambda: _FakeConn())
    monkeypatch.setattr(aa, "upsert_case", lambda conn, case: upserted.append(case))
    return cases_path, cand_path, upserted


class TestConfidenceParsing:
    def test_null_confidence_does_not_crash_and_is_treated_as_zero(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=None)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 0
        assert result["low_conf"] == 1
        cases = json.loads(cases_path.read_text())
        assert cases == []
        remaining = json.loads(cand_path.read_text())
        assert len(remaining) == 1

    def test_non_numeric_confidence_does_not_crash_and_is_treated_as_zero(
        self, tmp_path, monkeypatch
    ):
        candidate = _candidate(confidence="high")
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 0
        assert result["low_conf"] == 1
        cases = json.loads(cases_path.read_text())
        assert cases == []

    def test_missing_confidence_key_defaults_to_zero(self, tmp_path, monkeypatch):
        candidate = _candidate()
        del candidate["confidence"]
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 0
        assert result["low_conf"] == 1

    @pytest.mark.parametrize("raw", ["nan", "NaN", "inf", "-inf", "Infinity", "-Infinity"])
    def test_non_finite_confidence_strings_do_not_crash_and_are_treated_as_zero(
        self, tmp_path, monkeypatch, capsys, raw
    ):
        # Regression: Python's float() happily parses 'nan'/'inf'/etc with NO
        # exception, so the old (TypeError, ValueError)-only guard let these
        # through as legitimate floats. NaN comparisons are always False, so
        # `conf < threshold` never filters them out as low-confidence, and
        # json.dumps(..., allow_nan=True) then emits the bare (spec-invalid)
        # tokens NaN/Infinity into cases.json, which a strict JSON parser
        # (e.g. the browser's JSON.parse loading cases.json/data.js) chokes
        # on -- corrupting the whole file's worth of cases.
        candidate = _candidate(confidence=raw)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        out = capsys.readouterr().out
        assert "WARN" in out
        assert "unparsable confidence" in out
        assert result["accepted"] == 0
        assert result["low_conf"] == 1
        cases = json.loads(cases_path.read_text())
        assert cases == []
        raw_cases_text = cases_path.read_text()
        for token in ("NaN", "Infinity", "-Infinity"):
            assert token not in raw_cases_text

    @pytest.mark.parametrize("raw", ["nan", "inf", "-inf"])
    def test_non_finite_confidence_with_accept_all_is_coerced_to_zero_not_written_raw(
        self, tmp_path, monkeypatch, raw
    ):
        # Even with --accept-all (which bypasses the low-confidence filter
        # entirely), a non-finite confidence must still be coerced to 0.0
        # before being persisted -- never written verbatim as NaN/Infinity.
        candidate = _candidate(confidence=raw)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, accept_all=True, rebuild_site=False)

        assert result["accepted"] == 1
        raw_cases_text = cases_path.read_text()
        for token in ("NaN", "Infinity", "-Infinity"):
            assert token not in raw_cases_text
        cases = json.loads(cases_path.read_text())
        assert cases[0]["confidence"] == 0.0


class TestThresholdBoundary:
    def test_confidence_equal_to_threshold_is_accepted(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=0.65)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 1
        assert result["low_conf"] == 0
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.65

    def test_confidence_just_below_threshold_is_rejected(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=0.649999)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 0
        assert result["low_conf"] == 1
        cases = json.loads(cases_path.read_text())
        assert cases == []


class TestAcceptAll:
    def test_accept_all_ignores_confidence(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=0.0)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, accept_all=True, rebuild_site=False)

        assert result["accepted"] == 1
        assert result["low_conf"] == 0
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1

    def test_accept_all_ignores_null_confidence_too(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=None)
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, accept_all=True, rebuild_site=False)

        assert result["accepted"] == 1
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.0


class TestUnicodeWrite:
    def test_non_ascii_fields_are_not_escaped_on_write(self, tmp_path, monkeypatch):
        candidate = _candidate(
            title="Em—dash Project", blurb="≈ halfway there · unresolved", confidence=0.9
        )
        cases_path, cand_path, _ = _setup(tmp_path, monkeypatch, [candidate])

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 1
        raw = cases_path.read_text()
        assert "—" in raw
        assert "≈" in raw
        assert "·" in raw
        assert "\\u" not in raw


class TestSQLiteSyncScope:
    def test_only_newly_accepted_cases_are_synced_to_sqlite(self, tmp_path, monkeypatch):
        existing_case = {
            "id": "existing1", "title": "Existing", "era": "2000s", "status": "stalled",
            "score": 30, "from": "Energy", "unlocks": [], "blurb": "b", "then": "t",
            "blocker": "blk", "blockerType": "Energy density", "unlock": "", "now": "",
            "impact": [], "diff": [],
        }
        candidate = _candidate(id="newcase", confidence=0.9)
        cases_path, cand_path, upserted = _setup(
            tmp_path, monkeypatch, [candidate], cases=[existing_case]
        )

        result = aa.run(threshold=0.65, rebuild_site=False)

        assert result["accepted"] == 1
        # Only the newly-accepted case should be upserted, not the pre-existing one.
        assert len(upserted) == 1
        assert upserted[0]["id"] == "newcase"
