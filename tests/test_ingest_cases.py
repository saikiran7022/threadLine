"""Tests for pipeline/ingest_cases.py — no network, no LLM calls."""
from __future__ import annotations

from unittest.mock import patch

import pytest

import pipeline.ingest_cases as ic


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
