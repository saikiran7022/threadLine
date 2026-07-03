from __future__ import annotations

import json

import pipeline.rejudge as rj


def _setup(tmp_path, monkeypatch, signals, cases):
    signals_path = tmp_path / "signals.json"
    cases_path = tmp_path / "cases.json"
    signals_path.write_text(json.dumps(signals))
    cases_path.write_text(json.dumps(cases))
    monkeypatch.setattr(rj, "SIGNALS", signals_path)
    monkeypatch.setattr(rj, "CASES", cases_path)
    return signals_path, cases_path


def _sig(case_id="c1", judge=None):
    return {
        "caseId": case_id,
        "provenance": "pipeline",
        "headline": "Some capability",
        "rationale": "New work in Materials advances X — overlapping the blocker for \"Widget\".",
        "sources": [{"title": "Some paper"}],
        "scores": {"judge": judge},
    }


def _case(case_id="c1"):
    return {"id": case_id, "title": "Widget", "blocker": "some blocker"}


class TestTransientFailuresDoNotPermanentlyRecordZero:
    def test_exception_leaves_judge_none_and_prints_fail_retry(self, tmp_path, monkeypatch, capsys):
        signals = [_sig()]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        def boom(*a, **k):
            raise RuntimeError("rate limited")

        monkeypatch.setattr(rj, "_judge_signal", boom)
        rj.run()

        out = capsys.readouterr().out
        assert "[FAIL-RETRY]" in out
        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] is None

    def test_unparseable_reply_leaves_judge_none(self, tmp_path, monkeypatch, capsys):
        signals = [_sig()]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj.llm, "ask_role", lambda *a, **k: "not-a-number")
        rj.run()

        out = capsys.readouterr().out
        assert "[FAIL-RETRY]" in out
        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] is None

    def test_retry_queue_still_picks_up_failed_signal_next_run(self, tmp_path, monkeypatch):
        signals = [_sig()]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        calls = {"n": 0}

        def flaky(case, sig):
            calls["n"] += 1
            raise RuntimeError("network error")

        monkeypatch.setattr(rj, "_judge_signal", flaky)
        rj.run()
        rj.run()  # second invocation should retry the same still-None signal

        assert calls["n"] == 2
        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] is None

    def test_successful_parse_persists_numeric_score(self, tmp_path, monkeypatch):
        signals = [_sig()]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj, "_judge_signal", lambda case, sig: 0.73)
        rj.run()

        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] == 0.73

    def test_already_scored_signals_are_not_reprocessed(self, tmp_path, monkeypatch):
        signals = [_sig(judge=0.5)]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        def fail_if_called(*a, **k):
            raise AssertionError("should not be called for already-judged signals")

        monkeypatch.setattr(rj, "_judge_signal", fail_if_called)
        rj.run()  # should print "nothing to do" and not touch _judge_signal
        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] == 0.5


class TestMalformedScoresField:
    def test_null_scores_dict_is_judged_not_crashed_on(self, tmp_path, monkeypatch):
        # Realistic scenario: migrate_signals.py's migrate() passes pre-existing
        # dict-shaped rows through untouched via out.append(row) with zero schema
        # validation, so a hand-edited or partially-written signal can have an
        # explicit JSON null for "scores" instead of a missing key or a dict.
        sig = _sig()
        sig["scores"] = None
        signals = [sig]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj, "_judge_signal", lambda case, sig: 0.42)
        rj.run()  # must not raise AttributeError: 'NoneType' object has no attribute 'get'

        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] == 0.42

    def test_missing_scores_key_is_judged_not_crashed_on(self, tmp_path, monkeypatch):
        sig = _sig()
        del sig["scores"]
        signals = [sig]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj, "_judge_signal", lambda case, sig: 0.55)
        rj.run()

        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] == 0.55

    def test_malformed_signal_does_not_abort_processing_of_other_signals(
        self, tmp_path, monkeypatch
    ):
        bad_sig = _sig(case_id="c1")
        bad_sig["scores"] = None
        good_sig = _sig(case_id="c2")
        signals = [bad_sig, good_sig]
        cases = [_case(case_id="c1"), _case(case_id="c2")]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj, "_judge_signal", lambda case, sig: 0.9)
        rj.run()

        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] == 0.9
        assert result[1]["scores"]["judge"] == 0.9


class TestUnicodeWrite:
    def test_non_ascii_characters_survive_as_literal_utf8(self, tmp_path, monkeypatch):
        sig = _sig()
        sig["headline"] = "Café capability — naïve résumé"
        signals = [sig]
        cases = [_case()]
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        monkeypatch.setattr(rj, "_judge_signal", lambda case, sig: 0.6)
        rj.run()

        raw = signals_path.read_text(encoding="utf-8")
        assert "Café capability — naïve résumé" in raw
        assert "\\u" not in raw


class TestOrphanedCaseIdIsSkippedGracefully:
    def test_unknown_case_id_is_skipped_not_judged_and_not_crashed_on(
        self, tmp_path, monkeypatch, capsys
    ):
        # Realistic scenario: cases.json is periodically edited/reviewed
        # (e.g. via review_cases.py) while old pipeline signals referencing a
        # since-deleted/merged/renamed case id linger in signals.json.
        signals = [_sig(case_id="deleted-case-id")]
        cases = [_case(case_id="c1")]  # note: does not include "deleted-case-id"
        signals_path, _ = _setup(tmp_path, monkeypatch, signals, cases)

        def fail_if_called(*a, **k):
            raise AssertionError("_judge_signal must not be called for an orphaned caseId")

        monkeypatch.setattr(rj, "_judge_signal", fail_if_called)
        rj.run()

        out = capsys.readouterr().out
        assert "[SKIP]" in out
        assert "deleted-case-id" in out
        result = json.loads(signals_path.read_text())
        assert result[0]["scores"]["judge"] is None
