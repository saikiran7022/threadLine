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
import json
import os
import re
from pathlib import Path

# Full field list from taxonomy.json, used as a last-resort fallback pool
# when a caller's unlocks_pool is entirely made up of the case's own field
# (see cross_field_unlocks()). Kept as a plain literal here (rather than
# loading taxonomy.json) to avoid adding a filesystem dependency to a
# tiny, widely-imported pure-logic helper module.
_ALL_FIELDS = [
    "Energy", "Transport", "Aerospace", "Computing & AI", "Materials & Chem",
    "Manufacturing", "Consumer Tech", "Earth & Resources",
]


def slugify(name: str, maxlen: int = 40) -> str:
    """Lowercase, collapse non-alnum runs to '-', trim, cap at maxlen.

    NOT collision-safe on its own -- this is just the base candidate.
    Pass the result through unique_suffix() (or call unique_id() directly)
    before treating it as a guaranteed-unique id.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:maxlen].rstrip("-")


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
        trimmed = base[: maxlen - len(suffix)].rstrip("-") if maxlen is not None else base
        candidate = f"{trimmed}{suffix}"
        if candidate not in used:
            return candidate
        i += 1


def unique_id(name: str, used: set, maxlen: int = 40) -> str:
    """Collision-safe replacement for the old bare `slug[:40]` truncation:
    slugify(name) run through unique_suffix() against `used`.
    """
    return unique_suffix(slugify(name, maxlen), used, maxlen=maxlen)


def normalize_title(title: str) -> str:
    """Whitespace/case-insensitive rerun-dedup key for a case title.

    Bug this fixes: gen_programmatic.py / gen_prog2.py..gen_prog24.py built
    their rerun-dedup guard as `{c["title"].lower() for c in existing}` and
    then `name.lower() in existing_titles`, with `.strip()` on neither side.
    A stray leading/trailing whitespace variant of an already-merged title
    (on either the incoming entry's `name` or an existing case's `title`)
    defeats the membership check, so a whitespace-variant rerun silently
    re-adds the same case as a "new" duplicate with a different generated
    id. seed_to_cases.py hit this same bug twice (see tests/test_seed_to_cases.py
    'Round-4 fix' / 'Round-5 fix') and now strips on both sides; this helper
    is that same fix, shared, so the gen_prog family can't diverge from it.
    """
    return (title or "").strip().lower()


def existing_title_set(existing: list) -> set:
    """Build the rerun-dedup set of normalized (stripped, lowercased) titles
    from a list of existing case dicts, e.g.
    `existing_title_set(json.loads(cases_json_text))`.
    """
    return {normalize_title(c.get("title", "")) for c in existing}


def atomic_write_json(path: "str | Path", data, **json_kwargs) -> None:
    """Write `data` as JSON to `path` atomically.

    Bug this fixes: every cases.json-mutating script in this area used to
    write directly to the live target file (`path.write_text(json.dumps(...))`
    or `json.dump(data, open(path, "w"))`), which truncates the file before
    the new content is fully written. If the process is killed mid-write
    (OOM, sandbox timeout, Ctrl-C) `path` is left truncated or containing
    invalid JSON, and nothing in the repo recovers automatically -- a human
    has to notice and manually restore the latest `cases.backup.*.json`.

    Fix: serialize to a sibling temp file in the same directory, then
    `os.replace()` it over `path`. `os.replace` is atomic at the filesystem
    level (same-filesystem rename), so a mid-write crash can only ever lose
    the temp file -- `path` itself is either the old complete content or the
    new complete content, never something in between.
    """
    path = Path(path)
    tmp = path.with_name(f"{path.name}.tmp.{os.getpid()}")
    tmp.write_text(json.dumps(data, **json_kwargs))
    os.replace(tmp, path)


def cross_field_unlocks(unlocks_pool: list, field: str, limit: int = 2) -> list:
    """Filter a blocker's candidate `unlocks` list so a case never lists its
    own `field` as one of the fields it unlocks.

    Bug this fixes: gen_programmatic.py / gen_prog2.py..gen_prog24.py used to
    do `unlocks = FIELD_BLOCKER_UNLOCKS.get(blocker_key, [...])` and then
    `"unlocks": unlocks[:2]` with no filtering against the case's own
    `field` -- so a case with from="Manufacturing" would frequently end up
    with unlocks=["Manufacturing", ...], listing itself as one of the fields
    it unlocks. This directly undermines ThreadLine's cross-field premise
    (see recorrelate_loop.py's docstring on "CROSS-FIELD candidate pairs").

    seed_to_cases.py already had the right idea inline
    (`unlocks = [u for u in unlocks_pool if u != field][:2] or [unlocks_pool[0]]`)
    -- this helper is that same logic, shared so future gen_prog files can't
    reintroduce the bug.

    Hardening: the original `filtered or [unlocks_pool[0]]` fallback still
    self-referenced `field` whenever `unlocks_pool` consisted ENTIRELY of the
    case's own field (e.g. a caller's `.get(blocker_key, ["Manufacturing"])`
    default landing on a case whose `field` is also "Manufacturing") --
    `filtered` is empty in that case, so it fell through to `unlocks_pool[0]`
    without re-checking it against `field`, reintroducing the exact
    self-reference bug this function exists to prevent. Now, if that
    degenerate fallback would still equal `field`, pick any other taxonomy
    field instead.
    """
    filtered = [u for u in unlocks_pool if u != field][:limit]
    if filtered:
        return filtered
    if unlocks_pool and unlocks_pool[0] != field:
        return [unlocks_pool[0]]
    # Degenerate pool: every candidate equals the case's own field. Fall
    # back to any other taxonomy field rather than shipping a self-reference.
    other_fields = [f for f in _ALL_FIELDS if f != field]
    return [other_fields[0]] if other_fields else [field]
