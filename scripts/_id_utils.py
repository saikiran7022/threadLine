#!/usr/bin/env python3
"""
_id_utils.py — shared collision-safe id-generation helpers for the
scripts/ case-generator family (seed_to_cases.py, gen_programmatic.py,
gen_prog2.py..gen_prog24.py, merge_everyday_unlocks.py).

Bug this fixes: every one of those scripts used to compute a case id with
its own copy of

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:40]

then treat `case_id in existing_ids` as "this case already exists" and
silently skip it. Two *different* titles whose first-40-chars slug to the
same value collide silently — the second, genuinely-new entry is dropped
and never makes it into data/cases.json, with no warning that anything
happened. merge_everyday_unlocks.py already avoided this for its own ids
via a candidate list + numeric-suffix loop; `unique_suffix()`/`unique_id()`
below extract that collision-safe scheme into one place so every caller
can share it instead of duplicating (and re-breaking) it 25x.
"""
from __future__ import annotations
import re


def slugify(name: str, maxlen: int = 40) -> str:
    """Lowercase, collapse non-alnum runs to '-', trim, cap at maxlen.

    NOT collision-safe on its own -- this is just the base candidate.
    Pass the result through unique_suffix() (or call unique_id() directly)
    before treating it as a guaranteed-unique id.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:maxlen]


def unique_suffix(base: str, used: set, maxlen: int | None = None, start: int = 1) -> str:
    """Return `base` if it's not already in `used`; otherwise append a
    numeric suffix (starting at `start`), trimming `base` as needed to
    respect `maxlen`, until the candidate is not in `used`.

    Does not mutate `used` -- callers should add the returned id to it
    once they've committed to using it (so a later call in the same batch
    doesn't hand out the same suffix twice).
    """
    base = base or "case"
    if maxlen is not None:
        base = base[:maxlen]
    if base not in used:
        return base
    i = start
    while True:
        suffix = str(i)
        trimmed = base[: maxlen - len(suffix)] if maxlen is not None else base
        candidate = f"{trimmed}{suffix}"
        if candidate not in used:
            return candidate
        i += 1


def unique_id(name: str, used: set, maxlen: int = 40) -> str:
    """Collision-safe replacement for the old bare `slug[:40]` truncation:
    slugify(name) run through unique_suffix() against `used`.
    """
    return unique_suffix(slugify(name, maxlen), used, maxlen=maxlen)
