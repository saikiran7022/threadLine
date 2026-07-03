"""Tests for the Phase 2 structured judge in pipeline/correlate.py.

_judge() must return {"score": float, "rationale": str, "mechanism": str}
and must NEVER raise, even on malformed LLM replies.
"""
from __future__ import annotations

import pipeline.correlate as correlate


CASE = {
    "id": "ev",
    "title": "The Electric Car",
    "then": "Electric cars were sold early 1900s and again in 1996.",
    "blocker": "Battery energy density and cost were too poor for range parity.",
    "now": "EVs are ~1 in 5 new cars sold globally.",
    "from": "Transport",
}

CAP = {
    "field": "Materials & Chem",
    "capability": "High energy density solid-state battery cell",
    "source_title": "Solid-state batteries for EVs",
}


def test_judge_parses_clean_json(monkeypatch):
    reply = '{"score": 0.85, "rationale": "Directly improves battery density.", "mechanism": "Solid-state cells raise energy density and cut cost, dissolving the range/cost blocker."}'
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: reply)

    result = correlate._judge(CASE, CAP)

    assert result["score"] == 0.85
    assert result["rationale"] == "Directly improves battery density."
    assert "Solid-state" in result["mechanism"]


def test_judge_parses_json_wrapped_in_prose(monkeypatch):
    reply = (
        "Sure, here is my assessment:\n"
        '{"score": 0.6, "rationale": "Some relevance.", "mechanism": "Improves cell chemistry."}\n'
        "Let me know if you need anything else."
    )
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: reply)

    result = correlate._judge(CASE, CAP)

    assert result["score"] == 0.6
    assert result["rationale"] == "Some relevance."
    assert result["mechanism"] == "Improves cell chemistry."


def test_judge_garbage_falls_back_without_exception(monkeypatch):
    reply = "I cannot answer that question, sorry!"
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: reply)

    result = correlate._judge(CASE, CAP)

    assert result == {"score": 0.0, "rationale": "", "mechanism": ""}


def test_judge_bare_number_string(monkeypatch):
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: "0.73")

    result = correlate._judge(CASE, CAP)

    assert result["score"] == 0.73
    assert result["rationale"] == ""
    assert result["mechanism"] == ""


def test_judge_clamps_out_of_range_score(monkeypatch):
    reply = '{"score": 1.7, "rationale": "Too high.", "mechanism": "n/a"}'
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: reply)

    result = correlate._judge(CASE, CAP)

    assert result["score"] == 1.0


def test_judge_never_raises_on_llm_exception(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("all providers failed")

    monkeypatch.setattr(correlate.llm, "ask_role", boom)

    result = correlate._judge(CASE, CAP)

    assert result == {"score": 0.0, "rationale": "", "mechanism": ""}


def test_judge_skips_malformed_leading_brace_group(monkeypatch):
    # A reasoning/thinking-mode backend may prose-wrap scratch notes containing
    # brace-delimited but non-JSON content before the real JSON answer. The
    # brace-scan must not stop at the first (unparsable) "{...}" and fall
    # through to the bare-float regex, which could grab a stray digit from
    # inside that junk (e.g. the "1" in "step: 1") as a wrong-looking score.
    reply = (
        "Reasoning: {step: 1, note: unquoted} "
        'Final: {"score": 0.8, "rationale": "good fit", "mechanism": "x"}'
    )
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: reply)

    result = correlate._judge(CASE, CAP)

    assert result["score"] == 0.8
    assert result["rationale"] == "good fit"
    assert result["mechanism"] == "x"


def test_judge_empty_reply(monkeypatch):
    monkeypatch.setattr(correlate.llm, "ask_role", lambda *a, **k: "")

    result = correlate._judge(CASE, CAP)

    assert result == {"score": 0.0, "rationale": "", "mechanism": ""}
