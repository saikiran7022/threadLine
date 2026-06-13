# Flagship Cited-Unlock List — Design

Date: 2026-06-13
Status: approved (brainstorm), implementation in progress

## Goal

Scale ThreadLine's correlation/insight surface by growing the **project side**
with a tight, deeply-researched set of ~15 high-impact stalled or failed
projects. Each project is paired with a hypothesized **unlock** grounded in a
real, citeable recent development — favoring cross-field unlocks, which are
ThreadLine's signature insight.

These are written as promotable case candidates and parked for human review;
they are never auto-published into `data/cases.json` (`.cursorrules` rule 6).

## Why this matters

- Today's 9 published cases in `data/cases.json` are retrospective (the unlock
  already happened: Li-ion, GPUs, shale drilling). This effort adds the
  forward-looking mode: projects where we *hypothesize* the unlock from recent
  papers / cross-field solutions.
- Each cited unlock is effectively a human-grade signal. The cross-field ones
  are exactly what the correlation engine exists to surface, so this seeds it
  with gold-standard examples.

## Source pool

- Primary: the 30 rigorously-researched programs in
  `data/seed_cancelled_programs.json` (already carry `why_stalled` + a mapped
  `blocker_reason`).
- Supplement: ~3-5 fresh marquee projects added only to fill gaps in field /
  blocker-class coverage.
- Exclusions: anything overlapping the 9 published cases in `data/cases.json`
  (EV, neural nets, enhanced geothermal, osmotic power, solar sails, MSRs,
  quiet supersonic, cargo airships, thermophotovoltaics) or the 2 existing
  candidates in `data/case_candidates.json`.

## Selection rubric (pick ~15)

Score each candidate, keep the top ~15:

1. **Impact** — breadth / magnitude of benefit if unblocked.
2. **Unlockability (tractability)** — a concrete recent development plausibly
   dissolves the *named* blocker (not vague hand-waving).
3. **Recency** — the unlock is from roughly the last 5 years.
4. **Cross-field bonus** — the unlock comes from a *different* field than the
   project. Target a **majority cross-field** across the final set.
5. **Coverage** — spread across the 8 `fields` and 10 `blocker_classes` in
   `taxonomy.json`; no overlap with existing cases/candidates.

## Per-entry schema

A superset of the `cases.json` schema (`CASE_KEYS` in
`pipeline/ingest_cases.py`) so entries are promotable via `make review`.

Case fields (survive promotion):
- `id` — short slug, unique vs cases + candidates
- `title`, `era`, `status` (`"stalled"`), `from` (a `taxonomy.json` field)
- `unlocks` — up to 2 fields the revival would benefit
- `blurb`, `then`, `blocker`, `blockerType` (a `taxonomy.json` blocker label)
- `unlock` — narrative naming the development; **embed the primary citation as
  a markdown link** so the source survives promotion into `cases.json`
- `now` — forward-looking ("could now…")
- `impact` — 4 `[stat, caption]` pairs
- `diff` — 4 `[axis, then, now]` rows

Extra fields (for review/records; not carried by `CASE_KEYS` on accept):
- `unlock_sources` — `[{title, url, year, field, relation: "same"|"cross"}]`,
  >=1 required
- `score` — proposed revival/impact score (30-99 range, like cases)
- `impact_score`, `tractability_score` — rubric sub-scores (0-10)
- `cross_field` — bool
- `rationale` — one line on why high-impact and why now
- `source_url` — primary unlock URL (shown by `review_cases.py`)

## Validation

- Every `blockerType` is a valid label in `taxonomy.json`.
- Every `from` and every `unlocks` entry is a valid field in `taxonomy.json`.
- Every entry has >=1 `unlock_source` with a real URL, and the primary URL is
  embedded as a markdown link in `unlock`.
- Dedupe `title` and `id` against the 9 cases + 30 seeds + 2 candidates.
- Majority of entries are `cross_field: true`.

## Destination & review flow

- Append entries to `data/case_candidates.json` so the existing
  `python -m pipeline.review_cases` (`make review`) TUI works.
- Promotion into `data/cases.json` is a human step. Note: `review_cases.py`
  copies only `CASE_KEYS` + `source_url` on accept, so `unlock_sources` and the
  rubric metadata do not survive promotion — which is why the primary citation
  is also embedded inline in the `unlock` narrative.

## Execution

1. Score seeds + pick fresh additions → ~15 shortlist.
2. Research a cited unlock per entry (parallelize via research subagents).
3. Author the rich candidate JSON entries.
4. Validate + append to `data/case_candidates.json`.
5. Update `HANDOFF.md`.
