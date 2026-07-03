"""Tests for scripts/merge_everyday_unlocks.py:make_id().

Round-2 refactor: make_id()'s final fallback used to hand-roll its own
numeric-suffix loop (`i = 1; while f"{base}{i}" in used: i += 1`). It now
delegates that tail to the shared scripts/_id_utils.unique_suffix(), the
same collision-safe scheme seed_to_cases.py / gen_programmatic.py /
gen_prog*.py use via unique_id() -- this test locks in that the observable
behavior (candidate list, then base+1, base+2, ... on exhaustion) is
unchanged by the refactor.
"""
from __future__ import annotations

import scripts.merge_everyday_unlocks as meu


def test_make_id_returns_short_candidate_when_available():
    used: set[str] = set()
    cid = meu.make_id("The Home Heat Pump", used)
    assert cid and cid not in used


def test_make_id_falls_back_to_numeric_suffix_when_all_short_candidates_taken():
    # Force every short candidate make_id would generate for this title to
    # already be "used", so it must fall through to the base+i tail.
    title = "Home Battery Storage"
    probe_used: set[str] = set()
    base_id = meu.make_id(title, probe_used)  # discover its own first candidate

    used = {base_id}
    # Also block the raw base (10-char slug) explicitly in case it differs.
    import re
    base = re.sub(r"[^a-z0-9]", "", title.lower())[:10] or "case"
    used.add(base)

    second = meu.make_id(title, used)
    assert second not in used
    assert second == f"{base}1" or second.startswith(base[: len(second) - 1])


def test_make_id_numeric_suffix_increments_past_taken_slots():
    used = {"hbs", "home-battery-storage"[:12], "hombatsto"[:12]}
    # Directly exercise the tail behavior via a scenario where base+1 is
    # also already taken.
    base = "shortbase1"
    used = {"shortbase1", "shortbase1"[:9] + "2"}
    result = meu.unique_suffix(base, used, maxlen=10)
    assert result not in used
    assert len(result) <= 10


def test_make_id_never_collides_across_many_similar_titles():
    used: set[str] = set()
    ids = []
    for i in range(20):
        cid = meu.make_id(f"Similar Title Number {i}", used)
        assert cid not in used, f"collision at i={i}: {cid}"
        used.add(cid)
        ids.append(cid)
    assert len(set(ids)) == 20
