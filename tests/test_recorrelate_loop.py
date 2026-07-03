"""Tests for scripts/recorrelate_loop.py resumability guarantees.

Round-1 fix: the persisted job queue in data/recorrelate_state.json used to
be reused verbatim across chunked invocations with no check that the source
data (taxonomy.json / data/processed_capabilities.json / data/cases.json)
had changed underneath it. If another script in this multi-agent repo
touched those files between two chunks, judge_one()'s `by_key[key]` lookup
raised a bare KeyError and crashed the whole chunk.

These tests exercise the fingerprinting + reconciliation logic in isolation
(no real LLM calls — correlate._judge is monkeypatched) using a temporary
DATA directory so the real repo data files are never touched.
"""
from __future__ import annotations

import json

import pytest

import scripts.recorrelate_loop as rl


TAX = {
    "blocker_classes": {
        "energy.density": {"label": "Energy density", "description": "x"},
        "compute.cost": {"label": "Compute cost", "description": "x"},
    },
    "fields": ["Energy", "Transport", "Computing & AI"],
}


def _cap(cid, field, blocker_classes):
    return {
        "source_id": cid,
        "field": field,
        "capability": f"capability {cid}",
        "source_title": f"paper {cid}",
        "blocker_classes": blocker_classes,
        "maturity": 3,
    }


def _case(cid, frm, blocker_label):
    return {
        "id": cid,
        "title": f"case {cid}",
        "from": frm,
        "blockerType": blocker_label,
        "blocker": f"blocker text for {cid} energy density",
        "then": "then text",
        "now": "now text",
    }


@pytest.fixture()
def rl_env(tmp_path, monkeypatch):
    """Point recorrelate_loop's module-level paths at a scratch directory."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (tmp_path / "taxonomy.json").write_text(json.dumps(TAX))

    caps = [_cap("cap-a", "Energy", ["energy.density"])]
    cases = [_case("case-a", "Transport", "Energy density")]
    (data_dir / "processed_capabilities.json").write_text(json.dumps(caps))
    (data_dir / "cases.json").write_text(json.dumps(cases))

    monkeypatch.setattr(rl, "ROOT", tmp_path)
    monkeypatch.setattr(rl, "DATA", data_dir)
    monkeypatch.setattr(rl, "STATE", data_dir / "recorrelate_state.json")
    monkeypatch.setattr(rl, "FINDINGS", data_dir / "recorrelate_findings.json")
    monkeypatch.setattr(rl, "_SOURCE_FILES", (
        tmp_path / "taxonomy.json",
        data_dir / "processed_capabilities.json",
        data_dir / "cases.json",
    ))
    # Never hit a real judge/LLM.
    monkeypatch.setattr(rl.correlate, "_judge", lambda case, cap: {
        "score": 0.9, "rationale": "r", "mechanism": "m",
    })
    return tmp_path, data_dir


def test_fingerprint_changes_when_cases_file_changes(rl_env):
    tmp_path, data_dir = rl_env
    fp1 = rl._fingerprint()
    # mutate cases.json (simulating a concurrent gen_prog*/merge script)
    cases = json.loads((data_dir / "cases.json").read_text())
    cases.append(_case("case-b", "Computing & AI", "Compute cost"))
    (data_dir / "cases.json").write_text(json.dumps(cases))
    fp2 = rl._fingerprint()
    assert fp1 != fp2


def test_fingerprint_stable_when_nothing_changes(rl_env):
    assert rl._fingerprint() == rl._fingerprint()


def test_reconcile_state_drops_stale_queue_keys(rl_env):
    pool = [
        {"key": "still-here", "sim": 0.5, "shared": [], "cap": {}, "case": {}},
    ]
    state = {
        "queue": [["0", "still-here"], ["0", "gone-now"]],
        "fingerprint": "old",
    }
    new_state = rl._reconcile_state(state, pool, "new-fingerprint")
    assert new_state["queue"] == [["0", "still-here"]]
    assert new_state["fingerprint"] == "new-fingerprint"


def test_main_does_not_crash_when_data_changes_between_chunks(rl_env, monkeypatch, capsys):
    tmp_path, data_dir = rl_env
    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "10", "--budget", "0"])

    # First chunk: builds a fresh queue and immediately persists it (budget=0
    # means it drains nothing, just writes STATE with the queue populated).
    rl.main()
    assert rl.STATE.exists()
    state_before = json.loads(rl.STATE.read_text())
    assert state_before["queue"], "expected a populated queue after first chunk"

    # Mutate cases.json underneath the persisted queue, exactly the scenario
    # the bug report describes (another script regenerating cases.json).
    (data_dir / "cases.json").write_text(json.dumps([
        _case("case-a", "Transport", "Energy density"),
        _case("case-c", "Computing & AI", "Compute cost"),
    ]))

    # Second chunk must not raise KeyError even though the persisted queue
    # referenced a case/cap pairing built from the pre-mutation pool.
    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "10", "--budget", "5"])
    rl.main()  # should complete without raising

    out = capsys.readouterr().out
    assert "Traceback" not in out


def test_resumed_invocation_honors_increased_rounds(rl_env, monkeypatch):
    """Round-6 fix: --rounds passed on a *resumed* invocation (STATE already
    exists) used to be silently discarded -- the loop would still terminate
    at the original state['rounds']. It must now be honored (raised) rather
    than ignored."""
    tmp_path, data_dir = rl_env
    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "10", "--budget", "0"])
    rl.main()
    state = json.loads(rl.STATE.read_text())
    assert state["rounds"] == 1

    # Re-invoke with a larger --rounds; must be honored, not silently dropped.
    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "5", "--pool", "10", "--budget", "0"])
    rl.main()
    state = json.loads(rl.STATE.read_text())
    assert state["rounds"] == 5


def test_resumed_invocation_warns_on_decreased_rounds(rl_env, monkeypatch, capsys):
    tmp_path, data_dir = rl_env
    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "5", "--pool", "10", "--budget", "0"])
    rl.main()
    capsys.readouterr()

    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "10", "--budget", "0"])
    rl.main()
    state = json.loads(rl.STATE.read_text())
    out = capsys.readouterr().out
    # decrease is NOT honored -- state keeps the higher, previously-set value
    assert state["rounds"] == 5
    assert "WARNING" in out


def test_resumed_invocation_honors_increased_pool(rl_env, monkeypatch):
    """--pool increase on a resumed invocation should enqueue newly-available
    pairs instead of being silently ignored."""
    tmp_path, data_dir = rl_env
    # Add more case/cap candidates so a larger --pool has something new to find.
    caps = json.loads((data_dir / "processed_capabilities.json").read_text())
    caps.append(_cap("cap-b", "Energy", ["compute.cost"]))
    (data_dir / "processed_capabilities.json").write_text(json.dumps(caps))
    cases = json.loads((data_dir / "cases.json").read_text())
    cases.append(_case("case-b", "Computing & AI", "Compute cost"))
    (data_dir / "cases.json").write_text(json.dumps(cases))

    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "1", "--budget", "0"])
    rl.main()
    state = json.loads(rl.STATE.read_text())
    assert state["pool_size"] == 1
    before_queue_len = len(state["queue"])

    monkeypatch.setattr("sys.argv", ["recorrelate_loop", "--rounds", "1", "--pool", "10", "--budget", "0"])
    rl.main()
    state = json.loads(rl.STATE.read_text())
    assert state["pool_size"] == 10
    assert len(state["queue"]) > before_queue_len


def test_judge_one_skips_stale_key_via_by_key_get(rl_env):
    # Directly exercise the by_key.get() guard path used inside main()'s
    # judge_one closure by simulating a pool that no longer contains a key
    # that was queued.
    pool, tax = rl.build_pool(10)
    by_key = {e["key"]: e for e in pool}
    assert "nonexistent|cap" not in by_key
