"""Tests for scripts/sweep_thresholds.py cache-staleness detection.

Round-2 fix: build_matrix() used to reuse data/sweep_cache.json with NO
validation that it still corresponded to the current data/eval_pairs.json
or data/cases.json -- no count check, no fingerprint, nothing. If either
file changed after the cache was written, a rerun would silently grid
search against stale judge_score/cosine values with no warning.

build_matrix() now computes a lightweight mtime+size fingerprint of those
two files (mirroring scripts/recorrelate_loop.py's own
`_fingerprint()`/`_reconcile_state()` pattern), stores it alongside the
matrix in sweep_cache.json, and rebuilds (with a loud warning) whenever the
fingerprint no longer matches -- including for pre-fingerprint cache files
that are a bare list.

All tests run against a scratch DATA directory with `_judge`/embeddings
monkeypatched, so no real LLM/network calls are made and the real repo
data/ is never touched.
"""
from __future__ import annotations

import json
import time

import pytest

import scripts.sweep_thresholds as st


TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density", "description": "x"},
    },
    "fields": ["Energy", "Transport"],
}


def _case(cid="case-a"):
    return {
        "id": cid, "title": f"case {cid}", "from": "Transport",
        "blockerType": "Energy density", "blocker": "blocker text",
        "then": "then text", "now": "now text",
    }


def _pair(cid="case-a", label=True):
    return {"case_id": cid, "label": label, "cap": {
        "capability": "a capability", "field": "Energy", "blocker_classes": ["energy.density"],
    }}


@pytest.fixture()
def sweep_env(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (tmp_path / "taxonomy.json").write_text(json.dumps(TAX))
    (data_dir / "cases.json").write_text(json.dumps([_case()]))
    (data_dir / "eval_pairs.json").write_text(json.dumps([_pair()]))

    eval_pairs = data_dir / "eval_pairs.json"
    cases = data_dir / "cases.json"
    sweep_cache = data_dir / "sweep_cache.json"

    monkeypatch.setattr(st, "ROOT", tmp_path)
    monkeypatch.setattr(st, "DATA", data_dir)
    monkeypatch.setattr(st, "TAXONOMY", tmp_path / "taxonomy.json")
    monkeypatch.setattr(st, "EVAL_PAIRS", eval_pairs)
    monkeypatch.setattr(st, "CASES", cases)
    monkeypatch.setattr(st, "SWEEP_CACHE", sweep_cache)
    monkeypatch.setattr(st, "_FINGERPRINT_FILES", (eval_pairs, cases, tmp_path / "taxonomy.json"))

    monkeypatch.setattr(st, "_judge", lambda case, cap: {"score": 0.8})
    monkeypatch.setattr(st, "_cap_text", lambda cap: cap.get("capability", ""))
    monkeypatch.setattr(st, "_case_blocker_text", lambda case: case.get("blocker", ""))
    monkeypatch.setattr(st, "_label_to_ids", lambda tax: {"Energy density": ["energy.density"]})
    monkeypatch.setattr(st.embeddings, "embed", lambda texts: [[1.0, 0.0] for _ in texts])
    monkeypatch.setattr(st.embeddings, "cosine", lambda a, b: 0.5)

    return tmp_path, data_dir


def test_fingerprint_changes_when_eval_pairs_file_changes(sweep_env):
    fp1 = st._fingerprint()
    time.sleep(1.05)  # ensure mtime (1s resolution via int()) actually advances
    _, data_dir = sweep_env
    (data_dir / "eval_pairs.json").write_text(json.dumps([_pair(), _pair("case-b", False)]))
    fp2 = st._fingerprint()
    assert fp1 != fp2


def test_fingerprint_stable_when_nothing_changes(sweep_env):
    assert st._fingerprint() == st._fingerprint()


def test_build_matrix_writes_fingerprint_alongside_matrix(sweep_env):
    matrix = st.build_matrix()
    assert len(matrix) == 1
    raw = json.loads(st.SWEEP_CACHE.read_text())
    assert isinstance(raw, dict) and "fingerprint" in raw and "matrix" in raw
    assert raw["fingerprint"] == st._fingerprint()


def test_build_matrix_reuses_cache_when_fingerprint_matches(sweep_env, monkeypatch, capsys):
    st.build_matrix()  # populate cache

    def boom(*a, **kw):
        raise AssertionError("_judge should not be called when the cache is fresh")
    monkeypatch.setattr(st, "_judge", boom)

    matrix = st.build_matrix()
    assert len(matrix) == 1
    out = capsys.readouterr().out
    assert "loaded cached matrix" in out
    assert "WARNING" not in out


def test_build_matrix_rebuilds_and_warns_when_eval_pairs_changes(sweep_env, capsys):
    _, data_dir = sweep_env
    st.build_matrix()  # populate cache with 1 pair

    time.sleep(1.05)
    (data_dir / "eval_pairs.json").write_text(json.dumps([_pair(), _pair("case-a", False)]))

    matrix = st.build_matrix()
    out = capsys.readouterr().out
    assert "WARNING" in out and "stale" in out
    assert len(matrix) == 2, "must have recomputed against the updated eval_pairs.json, not the stale cache"


def test_build_matrix_rebuilds_and_warns_when_taxonomy_changes(sweep_env, monkeypatch, capsys):
    """Round-4 fix: _FINGERPRINT_FILES used to omit taxonomy.json even though
    build_matrix() derives label_map (and therefore each row's tax_hit) from
    it -- editing taxonomy.json's blocker_classes after the cache was written
    used to leave the stale tax_hit values silently in place. This test
    makes _label_to_ids genuinely depend on the taxonomy content (unlike the
    fixture's fixed stub) so a real mapping change is observable."""
    tmp_path, data_dir = sweep_env

    def label_to_ids(tax):
        return {"Energy density": list(tax.get("blocker_classes", {}).keys())}
    monkeypatch.setattr(st, "_label_to_ids", label_to_ids)

    st.build_matrix()  # populate cache; "energy.density" maps -> tax_hit True
    cached = json.loads(st.SWEEP_CACHE.read_text())["matrix"]
    assert cached[0]["tax_hit"] is True

    time.sleep(1.05)  # ensure mtime (1s resolution via int()) actually advances
    new_tax = {
        "blocker_classes": {"other.blocker": {"label": "Energy density", "description": "x"}},
        "fields": ["Energy", "Transport"],
    }
    (tmp_path / "taxonomy.json").write_text(json.dumps(new_tax))

    matrix = st.build_matrix()
    out = capsys.readouterr().out
    assert "WARNING" in out and "stale" in out
    assert len(matrix) == 1
    assert matrix[0]["tax_hit"] is False, (
        "tax_hit must reflect the updated taxonomy.json mapping, not the stale cached True"
    )


def test_build_matrix_treats_pre_fingerprint_cache_as_stale(sweep_env, capsys):
    """Old-format sweep_cache.json (a bare list, no fingerprint wrapper)
    must not be silently trusted -- it should warn and rebuild."""
    st.SWEEP_CACHE.write_text(json.dumps([
        {"case_id": "case-a", "label": True, "tax_hit": True, "cosine": 0.99, "judge_score": 0.99},
    ]))

    matrix = st.build_matrix()
    out = capsys.readouterr().out
    assert "WARNING" in out
    # rebuilt value (judge stubbed to 0.8), not the stale 0.99 from the old cache
    assert matrix[0]["judge_score"] == 0.8


def test_build_matrix_rebuild_flag_forces_recompute_even_if_fresh(sweep_env, monkeypatch):
    st.build_matrix()
    calls = []
    monkeypatch.setattr(st, "_judge", lambda case, cap: (calls.append(1), {"score": 0.8})[1])
    st.build_matrix(rebuild=True)
    assert calls, "--rebuild must always recompute regardless of fingerprint match"
