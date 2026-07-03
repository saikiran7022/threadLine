"""Tests for pipeline/extract.py — no network, no LLM calls except mocked."""
from __future__ import annotations

import json
import re
import threading
import time

import pytest

import pipeline.extract as extract_mod


# --------------------------------------------------------------------------- #
# _atomic_write_json — crash-safe writes (must never leave a truncated file)
# --------------------------------------------------------------------------- #

class TestAtomicWriteJson:
    def test_normal_write_produces_valid_json(self, tmp_path):
        target = tmp_path / "extracted_capabilities.json"
        extract_mod._atomic_write_json(target, [{"capability": "x"}])

        assert json.loads(target.read_text()) == [{"capability": "x"}]

    def test_crash_mid_write_leaves_previous_file_untouched(self, tmp_path, monkeypatch):
        """A crash mid-flush (here: os.replace raising, simulating a kill -9
        right before the atomic rename lands) must leave the previously
        -committed file byte-for-byte intact — not a truncated/corrupt one
        that would raise json.JSONDecodeError on the next run's resume."""
        target = tmp_path / "inbox.json"
        original = json.dumps([{"id": "a:1"}, {"id": "a:2"}])
        target.write_text(original)

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(extract_mod.os, "replace", boom)

        with pytest.raises(OSError):
            extract_mod._atomic_write_json(target, [])

        assert target.read_text() == original
        assert json.loads(target.read_text()) == [{"id": "a:1"}, {"id": "a:2"}]

    def test_crash_mid_write_cleans_up_temp_file(self, tmp_path, monkeypatch):
        target = tmp_path / "extracted_capabilities.json"
        target.write_text("[]")

        def boom(*a, **k):
            raise OSError("simulated crash mid-write")

        monkeypatch.setattr(extract_mod.os, "replace", boom)

        with pytest.raises(OSError):
            extract_mod._atomic_write_json(target, [{"x": 1}])

        leftovers = [p for p in tmp_path.iterdir() if p.name != target.name]
        assert leftovers == []


TAX = {
    "fields": ["Energy", "Transport", "Computing & AI", "Materials & Chem"],
    "blocker_classes": {
        "energy.density": {"label": "Energy density", "description": "..."},
        "material.limits": {"label": "Material limits", "description": "..."},
    },
    "arxiv_categories": {
        "cond-mat.mtrl-sci": "Materials & Chem",
        "cs.LG": "Computing & AI",
    },
}


# --------------------------------------------------------------------------- #
# _gate_prompt — source-type routing
# --------------------------------------------------------------------------- #

class TestGatePrompt:
    def test_rss_uses_non_academic_prompt(self):
        prompt = extract_mod._gate_prompt("rss", "taxonomy text", {
            "title": "Some News", "abstract": "abstract text",
        })
        assert "NOT an academic paper" in prompt
        assert "Source: Some News" in prompt

    def test_github_archived_uses_non_academic_prompt(self):
        prompt = extract_mod._gate_prompt("github_archived", "taxonomy text", {
            "title": "some/repo", "abstract": "readme text",
        })
        assert "NOT an academic paper" in prompt

    def test_arxiv_uses_academic_prompt(self):
        prompt = extract_mod._gate_prompt("arxiv", "taxonomy text", {
            "title": "A Paper", "abstract": "abstract text",
        })
        assert "Paper title: A Paper" in prompt
        assert "NOT an academic paper" not in prompt

    def test_semantic_scholar_uses_academic_prompt(self):
        prompt = extract_mod._gate_prompt("semantic_scholar", "taxonomy text", {
            "title": "A Paper", "abstract": "abstract text",
        })
        assert "Paper title: A Paper" in prompt

    def test_unknown_source_type_defaults_to_academic_prompt(self):
        prompt = extract_mod._gate_prompt("some_new_source", "taxonomy text", {
            "title": "A Paper", "abstract": "abstract text",
        })
        assert "Paper title: A Paper" in prompt

    def test_abstract_truncated_to_2000_chars(self):
        long_abstract = "x" * 5000
        prompt = extract_mod._gate_prompt("arxiv", "taxonomy text", {
            "title": "T", "abstract": long_abstract,
        })
        assert "x" * 2000 in prompt
        assert "x" * 2001 not in prompt


# --------------------------------------------------------------------------- #
# _heuristic_extract — keyword-to-blocker-class mapping (--dry-run)
# --------------------------------------------------------------------------- #

class TestHeuristicExtract:
    def test_matching_keyword_returns_record(self):
        item = {
            "title": "Battery anode breakthrough", "abstract": "New anode material.",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec is not None
        assert "energy.density" in rec["blocker_classes"]

    def test_no_keyword_match_returns_none(self):
        item = {
            "title": "A totally unrelated topic", "abstract": "Nothing matches here.",
            "category": "cond-mat.mtrl-sci",
        }
        assert extract_mod._heuristic_extract(item, TAX) is None

    def test_multiple_keyword_matches_all_included(self):
        item = {
            "title": "Battery alloy composite", "abstract": "cathode and corrosion resistant coating",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec is not None
        assert "energy.density" in rec["blocker_classes"]
        assert "material.limits" in rec["blocker_classes"]

    def test_field_derived_from_known_category(self):
        item = {
            "title": "New alloy composite", "abstract": "corrosion resistant coating",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec["field"] == "Materials & Chem"

    def test_unknown_category_defaults_to_computing_ai(self):
        item = {
            "title": "battery anode research", "abstract": "anode material",
            "category": "some.unknown.category",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec["field"] == "Computing & AI"

    def test_missing_category_defaults_to_computing_ai(self):
        item = {"title": "battery anode research", "abstract": "anode material"}
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec["field"] == "Computing & AI"

    def test_field_with_arrow_suffix_stripped(self):
        tax = dict(TAX)
        tax["arxiv_categories"] = {"cond-mat.mtrl-sci": "Parent -> Materials & Chem"}
        item = {
            "title": "battery anode research", "abstract": "anode material",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, tax)
        assert rec["field"] == "Materials & Chem"

    def test_case_insensitive_keyword_match(self):
        item = {
            "title": "BATTERY ANODE Research", "abstract": "",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec is not None

    def test_fixed_confidence_and_maturity(self):
        item = {
            "title": "battery anode research", "abstract": "",
            "category": "cond-mat.mtrl-sci",
        }
        rec = extract_mod._heuristic_extract(item, TAX)
        assert rec["maturity"] == 2
        assert rec["confidence"] == 0.6


# --------------------------------------------------------------------------- #
# run() --dry-run: never mutates the real harvest queue
# --------------------------------------------------------------------------- #

class TestRunDryRun:
    def _setup(self, tmp_path, monkeypatch, inbox_items):
        data = tmp_path / "data"
        data.mkdir()
        inbox_f = data / "inbox.json"
        caps_f = data / "extracted_capabilities.json"
        inbox_f.write_text(json.dumps(inbox_items))
        caps_f.write_text("[]")
        (tmp_path / "taxonomy.json").write_text(json.dumps(TAX))

        monkeypatch.setattr(extract_mod, "ROOT", tmp_path)
        monkeypatch.setattr(extract_mod, "DATA", data)
        monkeypatch.setattr(extract_mod, "INBOX", inbox_f)
        monkeypatch.setattr(extract_mod, "CAPS_OUT", caps_f)
        return inbox_f, caps_f

    def test_dry_run_does_not_clear_inbox(self, tmp_path, monkeypatch):
        items = [
            {"id": "a:1", "source": "arxiv", "title": "battery anode research",
             "abstract": "", "category": "cond-mat.mtrl-sci", "url": "", "published": ""},
        ]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        out = extract_mod.run(dry_run=True)

        assert len(out) == 1
        # --dry-run must write back the FULL original inbox, unchanged.
        assert json.loads(inbox_f.read_text()) == items

    def test_dry_run_kept_and_skipped_counts(self, tmp_path, monkeypatch):
        items = [
            {"id": "a:1", "source": "arxiv", "title": "battery anode research",
             "abstract": "", "category": "cond-mat.mtrl-sci", "url": "", "published": ""},
            {"id": "a:2", "source": "arxiv", "title": "unrelated topic entirely",
             "abstract": "nothing matches", "category": "cs.LG", "url": "", "published": ""},
        ]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        out = extract_mod.run(dry_run=True)

        assert len(out) == 1
        assert out[0]["source_id"] == "a:1"

    def test_malformed_item_missing_abstract_is_skipped_not_wedged_dry_run(self, tmp_path, monkeypatch):
        """Mirrors the live-path test of the same name: --dry-run must not
        crash uncaught when an inbox item is missing 'abstract' (or has
        abstract=None) or is missing 'title'. It should be skipped like a
        gated item, with the rest of the batch (and out/_flush) still
        processed normally."""
        malformed = {"id": "a:bad", "source": "arxiv", "title": "Bad item",
                     "abstract": None, "category": "cond-mat.mtrl-sci", "url": "", "published": ""}
        missing_abstract = {"id": "a:bad2", "source": "arxiv", "title": "Bad item 2",
                             "category": "cond-mat.mtrl-sci", "url": "", "published": ""}
        good = {"id": "a:1", "source": "arxiv", "title": "battery anode research",
                "abstract": "", "category": "cond-mat.mtrl-sci", "url": "", "published": ""}
        items = [malformed, missing_abstract, good]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        out = extract_mod.run(dry_run=True)

        # The good item was kept; the malformed ones were skipped, not crashed.
        assert len(out) == 1
        assert out[0]["source_id"] == "a:1"
        # --dry-run always writes back the full original inbox (never mutated).
        assert json.loads(inbox_f.read_text()) == items


# --------------------------------------------------------------------------- #
# run() live path — crash-safe resume via _flush_locked
# --------------------------------------------------------------------------- #

class TestRunLiveCrashSafeResume:
    def _setup(self, tmp_path, monkeypatch, inbox_items):
        data = tmp_path / "data"
        data.mkdir()
        inbox_f = data / "inbox.json"
        caps_f = data / "extracted_capabilities.json"
        inbox_f.write_text(json.dumps(inbox_items))
        caps_f.write_text("[]")
        (tmp_path / "taxonomy.json").write_text(json.dumps(TAX))

        monkeypatch.setattr(extract_mod, "ROOT", tmp_path)
        monkeypatch.setattr(extract_mod, "DATA", data)
        monkeypatch.setattr(extract_mod, "INBOX", inbox_f)
        monkeypatch.setattr(extract_mod, "CAPS_OUT", caps_f)
        return inbox_f, caps_f

    @staticmethod
    def _mk_item(n):
        return {"id": f"a:{n}", "source": "arxiv", "title": f"Paper {n}",
                "abstract": "abstract text", "url": "", "published": ""}

    def test_limit_slice_leaves_remainder_untouched(self, tmp_path, monkeypatch):
        items = [self._mk_item(1), self._mk_item(2), self._mk_item(3)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3, "confidence": 0.8,
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=2, extract_workers=1)

        assert len(out) == 2
        remaining_inbox = json.loads(inbox_f.read_text())
        # Only the un-sliced remainder (item 3) should still be in inbox.json.
        assert [it["id"] for it in remaining_inbox] == ["a:3"]

    def test_llm_failure_flushes_only_completed_items(self, tmp_path, monkeypatch):
        items = [self._mk_item(1), self._mk_item(2), self._mk_item(3)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if "Paper 2" in prompt:
                raise RuntimeError("quota exceeded")
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3, "confidence": 0.8,
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        with pytest.raises(SystemExit):
            extract_mod.run(dry_run=False, limit=None, extract_workers=1)

        remaining_ids = {it["id"] for it in json.loads(inbox_f.read_text())}
        # Item 1 completed successfully before the failure -> removed.
        assert "a:1" not in remaining_ids
        # Item 2 (the failing one) and item 3 (never confirmed complete)
        # must remain so a rerun can retry them.
        assert "a:2" in remaining_ids
        assert "a:3" in remaining_ids

        caps = json.loads(caps_f.read_text())
        assert len(caps) == 1
        assert caps[0]["source_id"] == "a:1"

    def test_non_dict_json_from_extract_role_does_not_crash(self, tmp_path, monkeypatch):
        """A syntactically valid JSON response that is a list/str/number/null
        (not an object) must not crash with AttributeError from rec.update()/
        rec.get() — it should be treated like an unparsable item and skipped."""
        items = [self._mk_item(1), self._mk_item(2)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            # Valid JSON, but a bare list instead of an object.
            return json.dumps(["not", "a", "dict"])

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=None, extract_workers=1)

        # Nothing kept (both items produced non-dict JSON) but no crash.
        assert out == []
        # Both items must be marked done — not left pending forever.
        remaining_inbox = json.loads(inbox_f.read_text())
        assert remaining_inbox == []

    def test_malformed_item_missing_abstract_is_skipped_not_wedged(self, tmp_path, monkeypatch):
        """An inbox item missing 'abstract' (or abstract=None) must not
        permanently wedge the crash-safe resume loop: it should be skipped
        (marked done) while other items in the batch still process normally,
        and it must not reappear in inbox.json to re-trigger the same crash
        on the next run."""
        malformed = {"id": "a:bad", "source": "arxiv", "title": "Bad item",
                     "abstract": None, "url": "", "published": ""}
        missing_abstract = {"id": "a:bad2", "source": "arxiv", "title": "Bad item 2",
                             "url": "", "published": ""}
        good = self._mk_item(1)
        items = [malformed, missing_abstract, good]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3, "confidence": 0.8,
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=None, extract_workers=1)

        # The good item was kept; the malformed ones were skipped, not crashed.
        assert len(out) == 1
        assert out[0]["source_id"] == "a:1"

        remaining_inbox = json.loads(inbox_f.read_text())
        assert remaining_inbox == []  # nothing left pending / re-wedged

    def test_malformed_item_missing_id_is_skipped_not_wedged(self, tmp_path, monkeypatch):
        """An inbox item with title+abstract present but no 'id' key must not
        crash done_ids.add(item["id"]) / _flush_locked()'s `it["id"]` lookup
        — it should be skipped like the missing-title/abstract case, while
        the rest of the batch still processes normally."""
        no_id = {"source": "arxiv", "title": "No id item",
                 "abstract": "abstract text", "url": "", "published": ""}
        good = self._mk_item(1)
        items = [no_id, good]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3, "confidence": 0.8,
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=None, extract_workers=1)

        assert len(out) == 1
        assert out[0]["source_id"] == "a:1"

        remaining_inbox = json.loads(inbox_f.read_text())
        assert remaining_inbox == []  # nothing left pending / re-wedged

    def test_string_confidence_from_llm_does_not_crash_with_min_confidence(self, tmp_path, monkeypatch):
        """A quoted-number 'confidence' (e.g. "0.8") from the LLM, combined
        with --min-confidence, must not raise TypeError comparing str < float
        — it should be coerced to a float and bucketed normally."""
        items = [self._mk_item(1)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3,
                "confidence": "0.8",  # string, not float
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=None, min_confidence=0.5, extract_workers=1)

        # 0.8 >= 0.5 threshold, so the item should be kept, not crash.
        assert len(out) == 1
        assert out[0]["source_id"] == "a:1"

    def test_string_confidence_below_threshold_is_skipped_not_crashed(self, tmp_path, monkeypatch):
        """A quoted-number 'confidence' below --min-confidence must be
        correctly bucketed as low-confidence-skipped, not crash."""
        items = [self._mk_item(1)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        def fake_ask_role(role, prompt, max_tokens=None):
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3,
                "confidence": "0.2",  # string, below threshold
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        out = extract_mod.run(dry_run=False, limit=None, min_confidence=0.5, extract_workers=1)

        assert out == []
        remaining_inbox = json.loads(inbox_f.read_text())
        assert remaining_inbox == []  # still marked done, not re-wedged

    def test_abort_cancels_pending_futures_not_yet_started(self, tmp_path, monkeypatch):
        """Once one item's LLM call exhausts its failover chain, the pool must
        cancel every still-queued (not-yet-started) item instead of letting
        the ThreadPoolExecutor's default context-manager shutdown (wait=True)
        run every already-submitted task to completion — that would burn LLM
        quota exactly when the code is trying to stop burning it."""
        n_items = 10
        items = [self._mk_item(n) for n in range(1, n_items + 1)]
        inbox_f, caps_f = self._setup(tmp_path, monkeypatch, items)

        started: set[int] = set()
        lock = threading.Lock()

        def fake_ask_role(role, prompt, max_tokens=None):
            m = re.search(r"Paper (\d+)", prompt)
            n = int(m.group(1)) if m else 0
            with lock:
                started.add(n)
            if n == 1:
                raise RuntimeError("quota exceeded")
            # Hold this worker busy long enough that the main thread's
            # abort+cancel has a wide window to reach the still-queued
            # (not-yet-started) items before a freed worker can grab them.
            time.sleep(0.15)
            if role == "gate":
                return "YES"
            return json.dumps({
                "capability": "does something", "field": "Energy",
                "blocker_classes": ["energy.density"], "maturity": 3, "confidence": 0.8,
            })

        monkeypatch.setattr(extract_mod.llm, "ask_role", fake_ask_role)

        with pytest.raises(SystemExit):
            extract_mod.run(dry_run=False, limit=None, extract_workers=2)

        # The failing item and whichever item(s) were already concurrently
        # running when it failed must have started — but cancellation must
        # have stopped the run well short of burning through all 10 items.
        assert 1 in started
        assert len(started) < n_items - 3, (
            f"expected cancellation to stop most queued work, but {len(started)}/"
            f"{n_items} items were started: {sorted(started)}"
        )
