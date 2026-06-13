from __future__ import annotations

import json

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
