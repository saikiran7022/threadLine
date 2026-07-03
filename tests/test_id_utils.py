"""Tests for scripts/_id_utils.py.

Round-2 fix: scripts/seed_to_cases.py:make_id(), scripts/gen_programmatic.py:
name_to_key(), and all 23 scripts/gen_prog2.py..gen_prog24.py copies of the
same helper used to do:

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:40]

with no collision handling. The caller then treated `case_id in
existing_ids` as "this case already exists" and silently skipped it — so
two *different* titles whose first-40-chars slug collided meant the second
(genuinely new) entry was dropped forever, with no warning it was an id
collision rather than a real duplicate.

These tests guard the shared, collision-safe replacement (`unique_id()` /
`unique_suffix()`) and its use inside gen_programmatic.py's build_new_cases().
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from _id_utils import cross_field_unlocks, slugify, unique_id, unique_suffix  # noqa: E402


def test_slugify_truncates_to_maxlen():
    name = "A" * 100
    assert len(slugify(name)) == 40
    assert len(slugify(name, maxlen=10)) == 10


def test_slugify_alone_can_collide_on_long_similar_names():
    # This documents the pre-fix landmine: two different titles that share
    # a >40-char common prefix slug identically once truncated.
    long1 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta First Variant"
    long2 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Second Variant"
    assert slugify(long1) == slugify(long2)


def test_unique_id_disambiguates_colliding_long_names():
    long1 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta First Variant"
    long2 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Second Variant"
    used: set[str] = set()
    id1 = unique_id(long1, used)
    used.add(id1)
    id2 = unique_id(long2, used)
    used.add(id2)
    assert id1 != id2
    # second id keeps the recognizable base with a numeric suffix
    assert id2.startswith(id1.rstrip("0123456789")[: len(id1) - 1][:38])
    assert len(id2) <= 40


def test_unique_id_returns_base_when_not_colliding():
    used: set[str] = {"some-other-id"}
    assert unique_id("Fresh New Title", used) == "fresh-new-title"


def test_unique_suffix_respects_maxlen():
    used = {"abcdefghij"}
    result = unique_suffix("abcdefghij", used, maxlen=10)
    assert len(result) <= 10
    assert result != "abcdefghij"
    assert result not in used


def test_unique_suffix_handles_empty_base():
    used: set[str] = set()
    assert unique_suffix("", used) == "case"


def test_unique_suffix_increments_until_unused():
    used = {"x", "x1", "x2"}
    assert unique_suffix("x", used) == "x3"


def test_cross_field_unlocks_filters_own_field():
    assert cross_field_unlocks(["Manufacturing", "Computing & AI"], "Manufacturing") == ["Computing & AI"]


def test_cross_field_unlocks_degenerate_pool_does_not_self_reference():
    """Round-5 fix: when unlocks_pool consists ENTIRELY of the case's own
    field (e.g. a caller's `.get(blocker_key, ["Manufacturing"])` fallback
    landing on a case whose field is also "Manufacturing"), the old
    `filtered or [unlocks_pool[0]]` fallback still returned [field] --
    exactly the self-reference bug this helper exists to prevent. It must
    now fall back to some other taxonomy field instead."""
    result = cross_field_unlocks(["Manufacturing"], "Manufacturing")
    assert result != ["Manufacturing"], "must not list the case's own field as what it unlocks"
    assert len(result) == 1


def test_cross_field_unlocks_empty_pool_does_not_crash():
    result = cross_field_unlocks([], "Manufacturing")
    assert isinstance(result, list) and len(result) == 1
    assert result != ["Manufacturing"]


def test_gen_programmatic_build_new_cases_disambiguates_id_collision(monkeypatch):
    import gen_programmatic as gp

    long1 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta First Variant"
    long2 = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Second Variant"
    fake_entries = [
        (long1, "2020s", "Energy", "manufacturing.precision", "why 1"),
        (long2, "2020s", "Energy", "manufacturing.precision", "why 2"),
    ]
    monkeypatch.setattr(gp, "ENTRIES", fake_entries)

    new_cases = gp.build_new_cases(existing=[])
    assert len(new_cases) == 2, "both distinct titles must survive, not be silently deduped"
    ids = [c["id"] for c in new_cases]
    assert len(set(ids)) == 2, f"expected unique ids, got collision: {ids}"
    titles = {c["title"] for c in new_cases}
    assert titles == {long1, long2}
