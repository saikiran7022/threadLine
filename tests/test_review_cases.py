from __future__ import annotations

import json

import pytest

import pipeline.review_cases as rc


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


def _setup(tmp_path, monkeypatch, candidates, cases=None):
    cases_path = tmp_path / "cases.json"
    cand_path = tmp_path / "case_candidates.json"
    ledger_path = tmp_path / "seen_case_pages.json"
    cases_path.write_text(json.dumps(cases or []))
    cand_path.write_text(json.dumps(candidates))
    ledger_path.write_text(json.dumps({}))
    monkeypatch.setattr(rc, "CASES", cases_path)
    monkeypatch.setattr(rc, "CANDIDATES", cand_path)
    monkeypatch.setattr(rc, "LEDGER", ledger_path)
    monkeypatch.setattr(rc, "build_site", type("B", (), {"run": staticmethod(lambda: None)}))
    return cases_path, cand_path


class TestEditValidation:
    def test_invalid_edit_keeps_original_and_does_not_flush(self, tmp_path, monkeypatch, capsys):
        original = _candidate()
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [original])

        edited = dict(original)
        edited["blockerType"] = "Bogus"
        monkeypatch.setattr(rc, "_edit", lambda rec: edited)

        inputs = iter(["e", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        out = capsys.readouterr().out
        assert "invalid edit" in out
        assert "not a taxonomy label" in out
        remaining = json.loads(cand_path.read_text())
        assert remaining[0]["blockerType"] == "Energy density"

    def test_valid_edit_is_kept_and_flushed(self, tmp_path, monkeypatch, capsys):
        original = _candidate()
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [original])

        edited = dict(original)
        edited["title"] = "Widget Project Renamed"
        monkeypatch.setattr(rc, "_edit", lambda rec: edited)

        inputs = iter(["e", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        remaining = json.loads(cand_path.read_text())
        assert remaining[0]["title"] == "Widget Project Renamed"


class TestAcceptValidation:
    def test_accept_with_stale_blockertype_is_rejected_and_kept_in_queue(
        self, tmp_path, monkeypatch, capsys
    ):
        candidate = _candidate(blockerType="Bogus Stale Label")
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        out = capsys.readouterr().out
        assert "invalid" in out
        assert "not a taxonomy label" in out

        cases = json.loads(cases_path.read_text())
        assert cases == []
        remaining = json.loads(cand_path.read_text())
        assert len(remaining) == 1
        assert remaining[0]["blockerType"] == "Bogus Stale Label"

    def test_accept_with_valid_candidate_copies_confidence(self, tmp_path, monkeypatch):
        candidate = _candidate(confidence=0.42)
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.42


class TestUnicodeWrite:
    def test_non_ascii_fields_are_not_escaped_on_write(self, tmp_path, monkeypatch):
        candidate = _candidate(
            title="Em—dash Project", blurb="≈ halfway there · unresolved", confidence=0.9
        )
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        raw = cases_path.read_text()
        assert "—" in raw
        assert "≈" in raw
        assert "·" in raw
        assert "\\u" not in raw


class TestConfidenceParsing:
    """Mirrors auto_accept.py's TestConfidenceParsing -- the [a]ccept path
    must coerce/validate confidence identically, since $EDITOR edits can
    trivially introduce null/non-numeric/missing confidence values."""

    def test_null_confidence_does_not_crash_and_is_treated_as_zero(
        self, tmp_path, monkeypatch, capsys
    ):
        candidate = _candidate(confidence=None)
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        out = capsys.readouterr().out
        assert "WARN" not in out  # None -> falls back to 0.0 silently, like auto_accept
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.0

    def test_non_numeric_confidence_does_not_crash_and_is_treated_as_zero(
        self, tmp_path, monkeypatch, capsys
    ):
        candidate = _candidate(confidence="high")
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        out = capsys.readouterr().out
        assert "WARN" in out
        assert "unparsable confidence" in out
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.0

    def test_missing_confidence_key_defaults_to_zero(self, tmp_path, monkeypatch, capsys):
        candidate = _candidate()
        del candidate["confidence"]
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.0

    @pytest.mark.parametrize("raw", ["nan", "NaN", "inf", "-inf", "Infinity", "-Infinity"])
    def test_non_finite_confidence_strings_do_not_crash_and_are_treated_as_zero(
        self, tmp_path, monkeypatch, capsys, raw
    ):
        # Regression: parse_confidence (shared with auto_accept.py) must
        # reject 'nan'/'inf'/etc strings, which float() parses without
        # raising -- otherwise the [a]ccept path here writes a bare NaN/
        # Infinity token via json.dumps(allow_nan=True), corrupting
        # cases.json for any strict JSON parser (e.g. the browser).
        candidate = _candidate(confidence=raw)
        cases_path, cand_path = _setup(tmp_path, monkeypatch, [candidate])

        inputs = iter(["a", "q"])
        monkeypatch.setattr("builtins.input", lambda *a: next(inputs))

        rc.run()

        out = capsys.readouterr().out
        assert "WARN" in out
        assert "unparsable confidence" in out
        cases = json.loads(cases_path.read_text())
        assert len(cases) == 1
        assert cases[0]["confidence"] == 0.0
        raw_cases_text = cases_path.read_text()
        for token in ("NaN", "Infinity", "-Infinity"):
            assert token not in raw_cases_text
