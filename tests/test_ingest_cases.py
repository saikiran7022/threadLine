"""Tests for pipeline/ingest_cases.py — no network, no LLM calls."""
from __future__ import annotations

import json
import re
import threading
import time
from unittest.mock import patch

import pytest

import pipeline.ingest_cases as ic


# --------------------------------------------------------------------------- #
# _atomic_write_json — crash-safe writes (must never leave a truncated file)
# --------------------------------------------------------------------------- #

class TestAtomicWriteJson:
    def test_normal_write_produces_valid_json(self, tmp_path):
        target = tmp_path / "case_candidates.json"
        ic._atomic_write_json(target, [{"id": "x"}])

        assert json.loads(target.read_text()) == [{"id": "x"}]

    def test_crash_mid_write_leaves_previous_file_untouched(self, tmp_path, monkeypatch):
        """A crash mid-flush (here: os.replace raising, simulating a kill -9
        right before the atomic rename lands) must leave the previously
        -committed candidates/ledger file byte-for-byte intact — not a
        truncated/corrupt one that would raise json.JSONDecodeError on the
        next run's resume, defeating the documented 'flushed after every
        page; rerun resumes' guarantee."""
        target = tmp_path / "seen_case_pages.json"
        original = json.dumps({"Page One": "candidate"})
        target.write_text(original)

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(ic.os, "replace", boom)

        with pytest.raises(OSError):
            ic._atomic_write_json(target, {"Page One": "candidate", "Page Two": "gated_out"})

        assert target.read_text() == original
        assert json.loads(target.read_text()) == {"Page One": "candidate"}

    def test_crash_mid_write_cleans_up_temp_file(self, tmp_path, monkeypatch):
        target = tmp_path / "case_candidates.json"
        target.write_text("[]")

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(ic.os, "replace", boom)

        with pytest.raises(OSError):
            ic._atomic_write_json(target, [{"id": "x"}])

        leftovers = [p for p in tmp_path.iterdir() if p.name != target.name]
        assert leftovers == []


# --------------------------------------------------------------------------- #
# Taxonomy fixture
# --------------------------------------------------------------------------- #

TAX = {
    "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
    "blocker_classes": {
        "energy.density": {"label": "Energy density", "description": "..."},
        "material.limits": {"label": "Material limits", "description": "..."},
        "regulation.trust": {"label": "Regulation & public trust", "description": "..."},
    },
}

VALID_LABELS = {m["label"] for m in TAX["blocker_classes"].values()}


def _base_rec(**overrides) -> dict:
    """Return a minimal valid case record."""
    rec = {
        "id": "mycase",
        "title": "My Stalled Project",
        "era": "1970–1985",
        "status": "stalled",
        "score": 35,
        "from": "Energy",
        "unlocks": ["Transport"],
        "blurb": "A project that stalled due to material limits.",
        "then": "It was developed for a decade.",
        "blocker": "The material was too brittle.",
        "blockerType": "Material limits",
        "unlock": "",
        "now": "",
        "impact": [["10 GW", "potential capacity"], ["$2B", "market size"]],
        "diff": [["efficiency", "30%", "—"], ["cost", "$1000/kg", "$200/kg"]],
    }
    rec.update(overrides)
    return rec


# --------------------------------------------------------------------------- #
# _validate — rejections
# --------------------------------------------------------------------------- #

class TestValidateRejects:
    def test_missing_key_returns_error(self):
        rec = _base_rec()
        del rec["blockerType"]
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "missing" in err.lower()

    def test_multiple_missing_keys(self):
        rec = _base_rec()
        del rec["blurb"]
        del rec["then"]
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "missing" in err.lower()

    def test_unknown_blocker_type_returns_error(self):
        rec = _base_rec(blockerType="Bogus blocker")
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "blockerType" in err

    def test_unknown_from_field_returns_error(self):
        rec = _base_rec(**{"from": "Biology"})
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "from" in err

    def test_valid_record_returns_none(self):
        rec = _base_rec()
        err = ic._validate(rec, TAX, set())
        assert err is None

    def test_null_title_does_not_raise_and_is_rejected(self):
        """A JSON `"title": null` LLM response must not crash _validate() (or
        propagate an AttributeError out of a later _is_dup() call) — it must
        be coerced to a safe string and rejected as an empty title."""
        rec = _base_rec(title=None)
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "title" in err.lower()
        assert isinstance(rec["title"], str)
        # Must be safe to pass to _is_dup() afterwards without raising.
        assert ic._is_dup(rec["title"], ["Some Existing Title"]) is False

    def test_empty_string_title_returns_error(self):
        rec = _base_rec(title="   ")
        err = ic._validate(rec, TAX, set())
        assert err is not None
        assert "title" in err.lower()

    def test_non_string_title_coerced_and_rejected(self):
        """Non-string, non-null types (e.g. a stray int/list) must also be
        coerced to str rather than reaching _is_dup() with a bad type."""
        rec = _base_rec(title=12345)
        err = ic._validate(rec, TAX, set())
        assert err is None
        assert rec["title"] == "12345"


# --------------------------------------------------------------------------- #
# _validate — coercions in place
# --------------------------------------------------------------------------- #

class TestValidateCoercions:
    def test_score_clamped_to_30_minimum(self):
        rec = _base_rec(score=5)
        ic._validate(rec, TAX, set())
        assert rec["score"] == 30

    def test_score_clamped_to_45_maximum(self):
        rec = _base_rec(score=99)
        ic._validate(rec, TAX, set())
        assert rec["score"] == 45

    def test_score_string_coerced_to_int(self):
        rec = _base_rec(score="38")
        ic._validate(rec, TAX, set())
        assert rec["score"] == 38

    def test_score_invalid_type_defaults_to_30(self):
        rec = _base_rec(score="not-a-number")
        ic._validate(rec, TAX, set())
        assert rec["score"] == 30

    def test_status_forced_to_stalled(self):
        rec = _base_rec(status="active")
        ic._validate(rec, TAX, set())
        assert rec["status"] == "stalled"

    def test_unlock_forced_to_empty_string(self):
        rec = _base_rec(unlock="some unlock text")
        ic._validate(rec, TAX, set())
        assert rec["unlock"] == ""

    def test_now_forced_to_empty_string(self):
        rec = _base_rec(now="some now text")
        ic._validate(rec, TAX, set())
        assert rec["now"] == ""

    def test_id_normalized_lowercase_alphanum(self):
        rec = _base_rec(id="My-Case_123!")
        ic._validate(rec, TAX, set())
        assert rec["id"] == "mycase123"

    def test_id_truncated_to_12_chars(self):
        rec = _base_rec(id="averylongidentifierhere")
        ic._validate(rec, TAX, set())
        assert len(rec["id"]) <= 12

    def test_id_collision_bumped_to_base2(self):
        rec = _base_rec(id="mycase")
        used = {"mycase"}
        ic._validate(rec, TAX, used)
        assert rec["id"] == "mycase2"

    def test_id_collision_bumped_further_to_base3(self):
        rec = _base_rec(id="mycase")
        used = {"mycase", "mycase2"}
        ic._validate(rec, TAX, used)
        assert rec["id"] == "mycase3"

    def test_unlocks_filters_unknown_fields(self):
        rec = _base_rec(unlocks=["Transport", "Biology", "Energy"])
        ic._validate(rec, TAX, set())
        assert "Biology" not in rec["unlocks"]
        assert "Transport" in rec["unlocks"]
        assert "Energy" in rec["unlocks"]

    def test_unlocks_capped_to_2(self):
        rec = _base_rec(unlocks=["Energy", "Transport", "Aerospace"])
        ic._validate(rec, TAX, set())
        assert len(rec["unlocks"]) <= 2

    def test_impact_rows_trimmed_to_2_cols(self):
        rec = _base_rec(impact=[["a", "b", "extra"], ["c", "d"]])
        ic._validate(rec, TAX, set())
        assert all(len(row) == 2 for row in rec["impact"])

    def test_impact_capped_to_4_rows(self):
        rec = _base_rec(impact=[["a", "b"]] * 6)
        ic._validate(rec, TAX, set())
        assert len(rec["impact"]) == 4

    def test_impact_rows_missing_2nd_col_dropped(self):
        rec = _base_rec(impact=[["a"], ["b", "ok"]])
        ic._validate(rec, TAX, set())
        assert len(rec["impact"]) == 1
        assert rec["impact"][0] == ["b", "ok"]

    def test_diff_rows_trimmed_to_3_cols(self):
        rec = _base_rec(diff=[["aspect", "then", "now", "extra"]])
        ic._validate(rec, TAX, set())
        assert len(rec["diff"][0]) == 3

    def test_diff_capped_to_4_rows(self):
        rec = _base_rec(diff=[["a", "b", "c"]] * 6)
        ic._validate(rec, TAX, set())
        assert len(rec["diff"]) == 4

    def test_diff_rows_missing_3rd_col_dropped(self):
        rec = _base_rec(diff=[["aspect", "then"], ["a", "b", "c"]])
        ic._validate(rec, TAX, set())
        assert len(rec["diff"]) == 1


# --------------------------------------------------------------------------- #
# _validate — JSON null impact/diff/unlocks must not crash (crash-safe guarantee)
# --------------------------------------------------------------------------- #

class TestValidateNullCoercions:
    """LLM output can emit `"impact": null` etc. instead of omitting the key.
    dict.get(key, default) only substitutes default when the key is ABSENT,
    so a present-but-null value must be handled explicitly or iterating it
    raises TypeError."""

    def test_null_impact_does_not_raise(self):
        rec = _base_rec(impact=None)
        err = ic._validate(rec, TAX, set())
        assert err is None
        assert rec["impact"] == []

    def test_null_diff_does_not_raise(self):
        rec = _base_rec(diff=None)
        err = ic._validate(rec, TAX, set())
        assert err is None
        assert rec["diff"] == []

    def test_null_unlocks_does_not_raise(self):
        rec = _base_rec(unlocks=None)
        err = ic._validate(rec, TAX, set())
        assert err is None
        assert rec["unlocks"] == []

    def test_all_three_null_at_once_does_not_raise(self):
        rec = _base_rec(impact=None, diff=None, unlocks=None)
        err = ic._validate(rec, TAX, set())
        assert err is None
        assert rec["impact"] == []
        assert rec["diff"] == []
        assert rec["unlocks"] == []


# --------------------------------------------------------------------------- #
# _is_dup
# --------------------------------------------------------------------------- #

class TestIsDup:
    def test_identical_title_is_dup(self):
        assert ic._is_dup("Supersonic Transport", ["Supersonic Transport"]) is True

    def test_near_identical_title_is_dup(self):
        assert ic._is_dup("Supersonic Transport Plane", ["Supersonic Transport"]) is True

    def test_completely_unrelated_is_not_dup(self):
        assert ic._is_dup("Nuclear Fusion Reactor", ["Supersonic Transport"]) is False

    def test_empty_existing_is_not_dup(self):
        assert ic._is_dup("Anything", []) is False

    def test_case_insensitive_normalization(self):
        assert ic._is_dup("supersonic transport", ["Supersonic Transport"]) is True

    def test_punctuation_normalized(self):
        assert ic._is_dup("Supersonic-Transport!", ["Supersonic Transport"]) is True

    def test_multi_existing_checks_all(self):
        existing = ["Nuclear Fusion Reactor", "Supersonic Transport"]
        assert ic._is_dup("Supersonic Transport Plane", existing) is True

    def test_partial_word_match_below_threshold_is_not_dup(self):
        assert ic._is_dup("Mars Colony", ["Nuclear Fusion Reactor"]) is False

    def test_high_ratio_skips_llm(self, monkeypatch):
        def boom(*a, **k):
            raise AssertionError("llm.ask_role should not be called above 0.82")
        monkeypatch.setattr(ic.llm, "ask_role", boom)
        assert ic._is_dup("Supersonic Transport", ["Supersonic Transport"]) is True

    def test_low_ratio_skips_llm(self, monkeypatch):
        def boom(*a, **k):
            raise AssertionError("llm.ask_role should not be called below 0.60")
        monkeypatch.setattr(ic.llm, "ask_role", boom)
        assert ic._is_dup("Nuclear Fusion Reactor", ["Supersonic Transport"]) is False

    def test_gray_zone_calls_llm_same(self, monkeypatch):
        monkeypatch.setattr(ic.llm, "ask_role", lambda role, prompt, tokens: "SAME")
        assert ic._is_dup("Hyperloop One", ["Hyperloop Transportation"]) is True

    def test_gray_zone_calls_llm_different(self, monkeypatch):
        monkeypatch.setattr(ic.llm, "ask_role", lambda role, prompt, tokens: "DIFFERENT")
        assert ic._is_dup("Hyperloop One", ["Hyperloop Transportation"]) is False

    def test_gray_zone_llm_error_falls_back_to_ratio(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("quota exceeded")
        monkeypatch.setattr(ic.llm, "ask_role", boom)
        assert ic._is_dup("Hyperloop One", ["Hyperloop Transportation"]) is False


# --------------------------------------------------------------------------- #
# _is_dup — inverted-index prefilter cuts SequenceMatcher comparisons
# --------------------------------------------------------------------------- #

class TestIsDupIndexPrefilter:
    def _make_large_existing(self, n=2000):
        # Distinct, unrelated titles so almost none share a token with our probe.
        return [f"Historical Widget Project Number {i} Variant" for i in range(n)]

    def test_index_prefilter_drastically_cuts_comparisons(self, monkeypatch):
        existing = self._make_large_existing(2000)
        existing.append("Supersonic Transport Aircraft Program")
        index = ic._build_dup_index(existing)

        calls = [0]
        real_ratio = ic.difflib.SequenceMatcher.ratio

        def counting_ratio(self):
            calls[0] += 1
            return real_ratio(self)

        monkeypatch.setattr(ic.difflib.SequenceMatcher, "ratio", counting_ratio)

        assert ic._is_dup("Supersonic Transport Aircraft", existing, index) is True
        # Without the prefilter this would run SequenceMatcher against all
        # 2001 titles; with it, only titles sharing a token (len>=4) with the
        # probe are compared — a small handful, not the whole corpus.
        assert calls[0] < 20, f"expected a small comparison set, got {calls[0]}"

    def test_no_index_falls_back_to_full_scan(self, monkeypatch):
        """Without an index argument, behavior is unchanged (used by tests /
        any caller not maintaining an index across calls)."""
        existing = self._make_large_existing(50)
        existing.append("Supersonic Transport Aircraft Program")

        calls = [0]
        real_ratio = ic.difflib.SequenceMatcher.ratio

        def counting_ratio(self):
            calls[0] += 1
            return real_ratio(self)

        monkeypatch.setattr(ic.difflib.SequenceMatcher, "ratio", counting_ratio)

        assert ic._is_dup("Supersonic Transport Aircraft", existing) is True
        assert calls[0] == len(existing)

    def test_build_dup_index_and_add_keep_index_correct(self):
        existing = ["Alpha Beta Gamma", "Delta Epsilon"]
        index = ic._build_dup_index(existing)
        assert 0 in index["alpha"]
        assert 1 in index["delta"]

        ic._add_to_dup_index(index, "Zeta Alpha Program", len(existing))
        existing.append("Zeta Alpha Program")
        assert 2 in index["alpha"]
        assert 2 in index["zeta"]

    def test_indexed_result_matches_non_indexed_result(self, monkeypatch):
        """The prefilter must not change is-dup verdicts vs. a full scan."""
        # Any gray-zone (0.60-0.82) title pair would call the LLM tie-breaker;
        # pin it deterministically so this test never makes a real call.
        monkeypatch.setattr(ic.llm, "ask_role", lambda role, prompt, tokens: "DIFFERENT")

        existing = self._make_large_existing(200)
        existing.append("Hyperloop Transportation Effort")
        index = ic._build_dup_index(existing)

        for probe in ("Hyperloop Transportation", "Nuclear Fusion Reactor", "Historical Widget Project Number 5 Variant"):
            assert ic._is_dup(probe, existing, index) == ic._is_dup(probe, existing)


# --------------------------------------------------------------------------- #
# discover — interleaving and ledger exclusion
# --------------------------------------------------------------------------- #

class TestDiscoverInterleaving:
    """discover() should interleave pages round-robin from each seed category."""

    def _make_api_map(self, mapping: dict):
        """Return a _category_members mock that serves from a dict: cat -> (pages, subcats)."""
        def fake_members(cat):
            return mapping.get(cat, ([], []))
        return fake_members

    def test_round_robin_interleave_two_seeds(self, monkeypatch):
        seed_a = "Category:Alpha"
        seed_b = "Category:Beta"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a, seed_b])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        api_map = {
            seed_a: (["a1", "a2", "a3"], []),
            seed_b: (["b1", "b2"], []),
        }
        with patch.object(ic, "_category_members", side_effect=self._make_api_map(api_map)):
            result = ic.discover(max_pages=10, ledger={})

        assert result == ["a1", "b1", "a2", "b2", "a3"]

    def test_max_pages_respected(self, monkeypatch):
        seed_a = "Category:Alpha"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        api_map = {seed_a: (["p1", "p2", "p3", "p4", "p5"], [])}
        with patch.object(ic, "_category_members", side_effect=self._make_api_map(api_map)):
            result = ic.discover(max_pages=3, ledger={})

        assert len(result) == 3

    def test_ledger_pages_excluded(self, monkeypatch):
        seed_a = "Category:Alpha"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        ledger = {"a1": "gated_out", "a3": "candidate"}
        api_map = {seed_a: (["a1", "a2", "a3"], [])}
        with patch.object(ic, "_category_members", side_effect=self._make_api_map(api_map)):
            result = ic.discover(max_pages=10, ledger=ledger)

        assert "a1" not in result
        assert "a3" not in result
        assert "a2" in result

    def test_list_of_pages_excluded(self, monkeypatch):
        seed_a = "Category:Alpha"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        api_map = {seed_a: (["a1", "List of things", "a2"], [])}
        with patch.object(ic, "_category_members", side_effect=self._make_api_map(api_map)):
            result = ic.discover(max_pages=10, ledger={})

        assert "List of things" not in result
        assert "a1" in result
        assert "a2" in result

    def test_subcategory_pages_included_at_depth_1(self, monkeypatch):
        seed_a = "Category:Alpha"
        sub_a = "Category:AlphaSub"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        api_map = {
            seed_a: (["a1"], [sub_a]),
            sub_a: (["s1", "s2"], []),
        }
        with patch.object(ic, "_category_members", side_effect=self._make_api_map(api_map)):
            result = ic.discover(max_pages=10, ledger={})

        assert "a1" in result
        assert "s1" in result
        assert "s2" in result

    def test_category_api_error_does_not_crash(self, monkeypatch):
        seed_a = "Category:Alpha"
        monkeypatch.setattr(ic, "SEED_CATEGORIES", [seed_a])
        monkeypatch.setattr(ic, "API_DELAY", 0)

        def raise_error(cat):
            raise OSError("network error")

        with patch.object(ic, "_category_members", side_effect=raise_error):
            result = ic.discover(max_pages=10, ledger={})

        assert result == []


# --------------------------------------------------------------------------- #
# run_from_seed — parallel extract (mocked LLM)
# --------------------------------------------------------------------------- #


class TestRunFromSeedParallel:
    @staticmethod
    def _write_seed_workspace(tmp_path):
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"
        cases_f.write_text("[]")
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        seeds = [
            {
                "name": f"Seed project {i}",
                "era": "2000-2010",
                "field": "Energy",
                "blocker_reason": "Material limits",
                "why_stalled": "Brittle materials under load.",
                "wikipedia_url": f"https://example.invalid/wiki/{i}",
                "notes": "",
            }
            for i in range(3)
        ]
        seed_path = data / "seeds.json"
        seed_path.write_text(json.dumps(seeds))
        return seed_path, cases_f, candidates_f, ledger_f

    def test_parallel_workers_overlap_llm_calls(self, tmp_path, monkeypatch):
        seed_path, cases_f, candidates_f, ledger_f = self._write_seed_workspace(tmp_path)
        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        peak = [0]
        cur = [0]
        mlock = threading.Lock()

        def rec_from_prompt(prompt: str) -> dict:
            m = re.search(r"Name: (.+)", prompt)
            name = (m.group(1) or "").strip() if m else "x"
            m2 = re.search(r"Seed project (\d+)", name)
            sid = m2.group(1) if m2 else "0"
            titles = {
                "0": "Helios fusion demonstrator unit one",
                "1": "VentureStar composite cryogenic tank effort",
                "2": "Prometheus JIMO nuclear electric propulsion",
            }
            return {
                "id": f"seed{sid}",
                "title": titles.get(sid, f"Other stalled program {sid}"),
                "era": "2000–2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            }

        def fake_ask_role(role, prompt, max_tokens):
            assert role == "extract"
            with mlock:
                cur[0] += 1
                peak[0] = max(peak[0], cur[0])
            time.sleep(0.08)
            with mlock:
                cur[0] -= 1
            return json.dumps(rec_from_prompt(prompt))

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        ic.run_from_seed(str(seed_path), seed_workers=3)
        assert peak[0] >= 3, f"expected overlapping LLM calls, peak concurrent={peak[0]}"

        out = json.loads(candidates_f.read_text())
        assert len(out) == 3

    def test_serial_seed_workers_peak_one(self, tmp_path, monkeypatch):
        seed_path, cases_f, candidates_f, ledger_f = self._write_seed_workspace(tmp_path)
        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        peak = [0]
        cur = [0]
        mlock = threading.Lock()

        def rec_from_prompt(prompt: str) -> dict:
            m = re.search(r"Name: (.+)", prompt)
            name = (m.group(1) or "").strip() if m else "x"
            m2 = re.search(r"Seed project (\d+)", name)
            sid = m2.group(1) if m2 else "0"
            titles = {
                "0": "Helios fusion demonstrator unit one",
                "1": "VentureStar composite cryogenic tank effort",
                "2": "Prometheus JIMO nuclear electric propulsion",
            }
            return {
                "id": f"seed{sid}",
                "title": titles.get(sid, f"Other stalled program {sid}"),
                "era": "2000–2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            }

        def fake_ask_role(role, prompt, max_tokens):
            with mlock:
                cur[0] += 1
                peak[0] = max(peak[0], cur[0])
            time.sleep(0.01)
            with mlock:
                cur[0] -= 1
            return json.dumps(rec_from_prompt(prompt))

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        ic.run_from_seed(str(seed_path), seed_workers=1)
        assert peak[0] == 1

    def test_abort_cancels_pending_futures_not_yet_started(self, tmp_path, monkeypatch):
        """When one seed's extract call exhausts its failover chain, the pool
        must cancel every still-queued (not-yet-started) seed instead of
        letting the ThreadPoolExecutor's default shutdown(wait=True) run every
        already-submitted extract call to completion against the same
        exhausted backend."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"
        cases_f.write_text("[]")
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        n_seeds = 10
        seeds = [
            {
                "name": f"Seed project {i}",
                "era": "2000-2010",
                "field": "Energy",
                "blocker_reason": "Material limits",
                "why_stalled": "Brittle materials under load.",
                "wikipedia_url": f"https://example.invalid/wiki/{i}",
                "notes": "",
            }
            for i in range(n_seeds)
        ]
        seed_path = data / "seeds.json"
        seed_path.write_text(json.dumps(seeds))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        started: set[int] = set()
        mlock = threading.Lock()

        def fake_ask_role(role, prompt, max_tokens):
            m = re.search(r"Seed project (\d+)", prompt)
            n = int(m.group(1)) if m else -1
            with mlock:
                started.add(n)
            if n == 0:
                raise RuntimeError("quota exceeded")
            # Hold this worker busy long enough that the abort+cancel has a
            # wide window to reach still-queued seeds before they can start.
            time.sleep(0.15)
            return json.dumps({
                "id": f"seed{n}",
                "title": f"Stalled program {n}",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        with pytest.raises(SystemExit):
            ic.run_from_seed(str(seed_path), seed_workers=2)

        assert 0 in started
        assert len(started) < n_seeds - 3, (
            f"expected cancellation to stop most queued work, but {len(started)}/"
            f"{n_seeds} seeds were started: {sorted(started)}"
        )


# --------------------------------------------------------------------------- #
# run() — main loop error handling: network hiccups vs LLM failures
# --------------------------------------------------------------------------- #

class TestRunMainLoopErrorHandling:
    @staticmethod
    def _write_workspace(tmp_path):
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"
        cases_f.write_text("[]")
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))
        return cases_f, candidates_f, ledger_f

    def _patch_workspace(self, tmp_path, monkeypatch):
        cases_f, candidates_f, ledger_f = self._write_workspace(tmp_path)
        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)
        monkeypatch.setattr(ic, "API_DELAY", 0)
        return cases_f, candidates_f, ledger_f

    def test_page_text_network_error_skips_page_and_continues(self, tmp_path, monkeypatch):
        """A transient network error fetching one page's text should not abort
        the whole run — it should be logged in the ledger and the loop should
        move on to the next page (mirrors discover()'s WARN+continue tolerance)."""
        _, candidates_f, ledger_f = self._patch_workspace(tmp_path, monkeypatch)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["bad_page", "good_page"])

        def fake_page_text(title):
            if title == "bad_page":
                raise OSError("network timeout")
            return "Some sufficiently long page text. " * 30

        monkeypatch.setattr(ic, "_page_text", fake_page_text)

        def fake_ask_role(role, prompt, max_tokens):
            if role == "gate":
                return "YES"
            return json.dumps({
                "id": "goodcase",
                "title": "Good Case",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        result = ic.run(max_pages=10)

        # The bad page must not have aborted the run — good_page was processed.
        assert len(result) == 1
        assert result[0]["title"] == "Good Case"

        ledger = json.loads(ledger_f.read_text())
        assert ledger["bad_page"] == "network_error"
        assert ledger["good_page"] == "candidate"

        candidates = json.loads(candidates_f.read_text())
        assert len(candidates) == 1

    def test_llm_failure_still_aborts_with_systemexit(self, tmp_path, monkeypatch):
        """An LLM (gate/extract) failure is treated differently from a network
        hiccup fetching page text: it must still raise SystemExit(1) so the
        operator can investigate quota/auth issues rather than silently
        skipping pages."""
        self._patch_workspace(tmp_path, monkeypatch)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["page_one", "page_two"])
        monkeypatch.setattr(ic, "_page_text", lambda title: "Some sufficiently long page text. " * 30)

        def fake_ask_role(role, prompt, max_tokens):
            raise RuntimeError("quota exceeded")

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        with pytest.raises(SystemExit):
            ic.run(max_pages=10)

    def test_validate_exception_rejects_page_instead_of_crashing(self, tmp_path, monkeypatch):
        """An unexpected exception inside _validate() (e.g. a future bug) must
        be caught and recorded as a rejection in the ledger, not propagate and
        kill the whole run — mirroring the JSONDecodeError handling already
        in place for unparsable LLM output."""
        _, candidates_f, ledger_f = self._patch_workspace(tmp_path, monkeypatch)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["bad_page", "good_page"])
        monkeypatch.setattr(ic, "_page_text", lambda title: "Some sufficiently long page text. " * 30)

        def fake_ask_role(role, prompt, max_tokens):
            if role == "gate":
                return "YES"
            return json.dumps({
                "id": "goodcase" if "good_page" in prompt else "badcase",
                "title": "Good Case" if "good_page" in prompt else "Bad Case",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        real_validate = ic._validate

        def flaky_validate(rec, tax, used_ids):
            if rec.get("id") == "badcase":
                raise RuntimeError("boom: unexpected validation bug")
            return real_validate(rec, tax, used_ids)

        monkeypatch.setattr(ic, "_validate", flaky_validate)

        result = ic.run(max_pages=10)

        assert len(result) == 1
        assert result[0]["title"] == "Good Case"

        ledger = json.loads(ledger_f.read_text())
        assert ledger["bad_page"].startswith("rejected: validation error")
        assert ledger["good_page"] == "candidate"

    def test_null_title_llm_response_rejected_not_aborted(self, tmp_path, monkeypatch):
        """A record with `"title": null` from the LLM must be rejected by
        _validate() and must NOT abort the run — subsequent pages must still
        be processed (regression for the _is_dup(None, ...) AttributeError
        that used to propagate out of the per-page loop uncaught)."""
        _, candidates_f, ledger_f = self._patch_workspace(tmp_path, monkeypatch)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["null_title_page", "good_page"])
        monkeypatch.setattr(ic, "_page_text", lambda title: "Some sufficiently long page text. " * 30)

        def fake_ask_role(role, prompt, max_tokens):
            if role == "gate":
                return "YES"
            is_null_page = "null_title_page" in prompt
            return json.dumps({
                "id": "nulltitlecase" if is_null_page else "goodcase",
                "title": None if is_null_page else "Good Case",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        result = ic.run(max_pages=10)

        # The null-title page must be rejected, not crash the loop — good_page
        # must still have been reached and kept.
        assert len(result) == 1
        assert result[0]["title"] == "Good Case"

        ledger = json.loads(ledger_f.read_text())
        assert ledger["null_title_page"].startswith("rejected:")
        assert ledger["good_page"] == "candidate"

        candidates = json.loads(candidates_f.read_text())
        assert len(candidates) == 1


# --------------------------------------------------------------------------- #
# run() / run_from_seed() — malformed cases.json / case_candidates.json entry
# missing 'title' must not crash the whole run at startup
# --------------------------------------------------------------------------- #

class TestExistingTitlesToleratesMissingTitle:
    def test_run_tolerates_entry_missing_title_in_cases_and_candidates(self, tmp_path, monkeypatch):
        """A single malformed entry (missing 'title') in cases.json or
        case_candidates.json must not raise KeyError before a single page
        is processed — the run must proceed and still dedupe correctly
        against the well-formed entries."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"

        # One well-formed case, one malformed (missing 'title') case.
        cases_f.write_text(json.dumps([
            {"id": "wellformed1", "title": "Existing Well Formed Case"},
            {"id": "malformed1"},  # <-- no 'title' key
        ]))
        # Same shape in candidates.
        candidates_f.write_text(json.dumps([
            {"id": "wellformed2", "title": "Existing Candidate Case"},
            {"id": "malformed2"},  # <-- no 'title' key
        ]))
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)
        monkeypatch.setattr(ic, "API_DELAY", 0)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["good_page"])
        monkeypatch.setattr(ic, "_page_text", lambda title: "Some sufficiently long page text. " * 30)

        def fake_ask_role(role, prompt, max_tokens):
            if role == "gate":
                return "YES"
            return json.dumps({
                "id": "newcase",
                "title": "Brand New Stalled Case",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        # Must not raise KeyError. run() returns the full accumulated
        # candidates list (pre-existing + newly discovered this run).
        result = ic.run(max_pages=10)

        assert len(result) == 3
        assert {"title": "Brand New Stalled Case"}.items() <= next(
            r for r in result if r.get("id") == "newcase"
        ).items()

        candidates = json.loads(candidates_f.read_text())
        titles = {c["title"] for c in candidates if "title" in c}
        assert "Brand New Stalled Case" in titles
        # The pre-existing malformed/well-formed entries were not touched.
        assert {"id": "wellformed2", "title": "Existing Candidate Case"} in candidates
        assert {"id": "malformed2"} in candidates

    def test_run_from_seed_tolerates_entry_missing_title(self, tmp_path, monkeypatch):
        """Same guard, exercised via run_from_seed()'s existing_titles build."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"

        cases_f.write_text(json.dumps([
            {"id": "wellformed1", "title": "Existing Well Formed Case"},
            {"id": "malformed1"},  # <-- no 'title' key
        ]))
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        seeds = [{
            "name": "Seed project 0",
            "era": "2000-2010",
            "field": "Energy",
            "blocker_reason": "Material limits",
            "why_stalled": "Brittle materials under load.",
            "wikipedia_url": "https://example.invalid/wiki/0",
            "notes": "",
        }]
        seed_path = data / "seeds.json"
        seed_path.write_text(json.dumps(seeds))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        def fake_ask_role(role, prompt, max_tokens):
            return json.dumps({
                "id": "seed0",
                "title": "Helios fusion demonstrator unit one",
                "era": "2000–2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        # Must not raise KeyError.
        result = ic.run_from_seed(str(seed_path), seed_workers=1)

        assert len(result) == 1
        assert result[0]["title"] == "Helios fusion demonstrator unit one"

        out = json.loads(candidates_f.read_text())
        assert len(out) == 1
        assert out[0]["title"] == "Helios fusion demonstrator unit one"

    def test_run_from_seed_null_title_rejected_not_aborted(self, tmp_path, monkeypatch):
        """A `"title": null` LLM response for one seed must be rejected
        cleanly and must not abort processing of the other seeds (regression
        for the uncaught _is_dup(None, ...) AttributeError inside _finalize())."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"
        cases_f.write_text("[]")
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        seeds = [
            {
                "name": "Seed project 0",
                "era": "2000-2010",
                "field": "Energy",
                "blocker_reason": "Material limits",
                "why_stalled": "Brittle materials under load.",
                "wikipedia_url": "https://example.invalid/wiki/0",
                "notes": "",
            },
            {
                "name": "Seed project 1",
                "era": "2000-2010",
                "field": "Energy",
                "blocker_reason": "Material limits",
                "why_stalled": "Brittle materials under load.",
                "wikipedia_url": "https://example.invalid/wiki/1",
                "notes": "",
            },
        ]
        seed_path = data / "seeds.json"
        seed_path.write_text(json.dumps(seeds))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        def fake_ask_role(role, prompt, max_tokens):
            is_seed0 = "Seed project 0" in prompt
            return json.dumps({
                "id": "seed0" if is_seed0 else "seed1",
                "title": None if is_seed0 else "Second stalled program",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        # Must not raise — the null-title seed is rejected, not fatal.
        result = ic.run_from_seed(str(seed_path), seed_workers=1)

        assert len(result) == 1
        assert result[0]["title"] == "Second stalled program"

        ledger = json.loads(ledger_f.read_text())
        assert ledger["Seed project 0"].startswith("rejected:")
        assert ledger["Seed project 1"] == "candidate"


# --------------------------------------------------------------------------- #
# run() / run_from_seed() — malformed cases.json / case_candidates.json entry
# missing 'id' must not crash the whole run at startup (sibling of the
# missing-'title' guard above — used_ids is built the same way).
# --------------------------------------------------------------------------- #

class TestExistingIdsToleratesMissingId:
    def test_run_tolerates_entry_missing_id_in_cases_and_candidates(self, tmp_path, monkeypatch):
        """A single malformed entry (missing 'id') in cases.json or
        case_candidates.json must not raise KeyError before a single page
        is processed — the run must proceed and still dedupe correctly
        against the well-formed entries."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"

        # One well-formed case, one malformed (missing 'id') case.
        cases_f.write_text(json.dumps([
            {"id": "wellformed1", "title": "Existing Well Formed Case"},
            {"title": "Malformed Case No Id"},  # <-- no 'id' key
        ]))
        candidates_f.write_text(json.dumps([
            {"id": "wellformed2", "title": "Existing Candidate Case"},
            {"title": "Malformed Candidate No Id"},  # <-- no 'id' key
        ]))
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)
        monkeypatch.setattr(ic, "API_DELAY", 0)

        monkeypatch.setattr(ic, "discover", lambda max_pages, ledger: ["good_page"])
        monkeypatch.setattr(ic, "_page_text", lambda title: "Some sufficiently long page text. " * 30)

        def fake_ask_role(role, prompt, max_tokens):
            if role == "gate":
                return "YES"
            return json.dumps({
                "id": "newcase",
                "title": "Brand New Stalled Case",
                "era": "2000-2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        # Must not raise KeyError.
        result = ic.run(max_pages=10)

        assert len(result) == 3
        assert any(r.get("id") == "newcase" for r in result)

        candidates = json.loads(candidates_f.read_text())
        titles = {c.get("title") for c in candidates}
        assert "Brand New Stalled Case" in titles
        # The pre-existing malformed/well-formed entries were not touched.
        assert {"id": "wellformed2", "title": "Existing Candidate Case"} in candidates
        assert {"title": "Malformed Candidate No Id"} in candidates

    def test_run_from_seed_tolerates_entry_missing_id(self, tmp_path, monkeypatch):
        """Same guard, exercised via run_from_seed()'s used_ids build."""
        data = tmp_path / "data"
        data.mkdir()
        cases_f = data / "cases.json"
        candidates_f = data / "case_candidates.json"
        ledger_f = data / "seen_case_pages.json"

        cases_f.write_text(json.dumps([
            {"id": "wellformed1", "title": "Existing Well Formed Case"},
            {"title": "Malformed Case No Id"},  # <-- no 'id' key
        ]))
        candidates_f.write_text("[]")
        ledger_f.write_text("{}")

        tax = {
            "fields": ["Energy", "Transport", "Aerospace", "Materials & Chem"],
            "blocker_classes": {
                "material.limits": {"label": "Material limits", "description": "..."},
            },
        }
        (tmp_path / "taxonomy.json").write_text(json.dumps(tax))

        seeds = [{
            "name": "Seed project 0",
            "era": "2000-2010",
            "field": "Energy",
            "blocker_reason": "Material limits",
            "why_stalled": "Brittle materials under load.",
            "wikipedia_url": "https://example.invalid/wiki/0",
            "notes": "",
        }]
        seed_path = data / "seeds.json"
        seed_path.write_text(json.dumps(seeds))

        monkeypatch.setattr(ic, "ROOT", tmp_path)
        monkeypatch.setattr(ic, "CASES", cases_f)
        monkeypatch.setattr(ic, "CANDIDATES", candidates_f)
        monkeypatch.setattr(ic, "LEDGER", ledger_f)

        def fake_ask_role(role, prompt, max_tokens):
            return json.dumps({
                "id": "seed0",
                "title": "Helios fusion demonstrator unit one",
                "era": "2000–2010",
                "status": "stalled",
                "score": 35,
                "from": "Energy",
                "unlocks": [],
                "blurb": "Short blurb for stalled project here ok.",
                "then": "It was developed for a decade in testing phase.",
                "blocker": "The material was too brittle under load conditions.",
                "blockerType": "Material limits",
                "unlock": "",
                "now": "",
                "impact": [["10 GW", "cap"], ["$2B", "mkt"]],
                "diff": [["eff", "30%", "—"], ["cost", "$1", "$2"]],
                "confidence": 0.9,
            })

        monkeypatch.setattr(ic.llm, "ask_role", fake_ask_role)

        # Must not raise KeyError.
        result = ic.run_from_seed(str(seed_path), seed_workers=1)

        assert len(result) == 1
        assert result[0]["title"] == "Helios fusion demonstrator unit one"

        out = json.loads(candidates_f.read_text())
        assert len(out) == 1
        assert out[0]["title"] == "Helios fusion demonstrator unit one"
