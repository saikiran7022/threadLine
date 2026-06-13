# ThreadLine Completion Plan

**Audience:** any coding agent (written for smaller models — every task names exact
files, functions, schemas, and a verification command). Work top to bottom; tasks
inside a phase are ordered. Commit after each task with the message given.

**Before starting:** read `HANDOFF.md` (state + conventions) and `CLAUDE.md`
(commands + pitfalls). Update `HANDOFF.md`'s Session Log when you stop.

## Ground rules (do not violate)

1. All LLM calls go through `pipeline/llm.py` → `llm.ask(model, prompt, max_tokens)`.
   Never import `anthropic` or call `subprocess claude` directly in other modules.
2. Models: gate = `claude-haiku-4-5`; extract/judge = `claude-sonnet-4-6`. Do not
   change model strings.
3. Any loop making LLM calls must persist progress to disk after EVERY item and
   resume cleanly on rerun. Copy the pattern in `pipeline/extract.py` (`_flush`,
   abort with `SystemExit(1)`, failed item stays at queue front).
4. Never write to `data/cases.json` automatically. Mined cases go to
   `data/case_candidates.json`; only `pipeline/review_cases.py` (human-driven)
   promotes them.
5. Never run `make demo` or `python -m pipeline.demo_reset` if `data/inbox.json`
   or `data/extracted_capabilities.json` contain live (non-`fix.*`) items —
   demo_reset wipes both files.
6. `data/seen_ids.json` (arXiv) and `data/seen_case_pages.json` (Wikipedia) are
   dedupe ledgers. Removing an id makes the pipeline reprocess (and re-pay for)
   that item. Only edit them when a task explicitly says so.
7. Live LLM runs consume the user's quota. Default to small batches
   (`--extract-limit 25`, `--max-pages 15`) unless the user asks for a full run.

## Architecture recap (1 minute)

- Past: `data/cases.json` — stalled projects, each with `blockerType` = a label
  from `taxonomy.json` `blocker_classes[*].label`.
- Present: `pipeline/ingest_arxiv.py` pulls papers → `pipeline/extract.py`
  (Haiku YES/NO gate, then Sonnet JSON: capability, field, `blocker_classes`
  taxonomy ids, maturity 1–5, confidence) → `data/extracted_capabilities.json`.
- `pipeline/correlate.py`: match = capability's taxonomy ids ∩ case's ids
  (labels→ids via `_label_to_ids`). Optional Sonnet judge scores relevance 0–1.
  `delta = clamp(round(maturity × relevance), 1, 5)`; case score += delta capped
  100. Emits signal objects (schema v1, `pipeline/signals.py
  build_pipeline_signal`) to `data/signals.json`; consumed caps move to
  `data/processed_capabilities.json`.
- `pipeline/build_site.py`: bundles fields/cases/signals/caps into `site/data.js`
  as `window.THREADLINE_DATA` (with `meta.schema_version`); `site/index.html`
  renders it.
- Case mining (new): `pipeline/ingest_cases.py` (Wikipedia → Haiku gate → Sonnet
  case JSON → fuzzy dedupe → `data/case_candidates.json`) and
  `pipeline/review_cases.py` (accept/edit/reject TUI → cases.json + rebuild).

---

## Phase A — Case-mining hardening

### A1. Expand seed categories ✅ partially done — verify and extend

File: `pipeline/ingest_cases.py`, constant `SEED_CATEGORIES`.

1. For each candidate category below, verify it is non-empty before adding:
   ```
   curl -s -A "ThreadLine/0.1" "https://en.wikipedia.org/w/api.php?action=query&list=categorymembers&cmtitle=Category:NAME&cmlimit=10&format=json"
   ```
   Candidates: `Category:Cancelled space launch vehicles`,
   `Category:Abandoned building and structure projects`,
   `Category:Proposed energy infrastructure`,
   `Category:Discontinued prototypes`, `Category:Hyperloop`,
   `Category:Cancelled computer hardware`.
2. Add only non-empty ones. Keep the list ≤ 12 seeds (BFS visits every seed +
   1 level of subcats each run; each category page costs an API call).
3. Verify: `python3 -m pipeline.ingest_cases --discover-only --max-pages 20`
   prints pages from several different seeds (discovery interleaves
   round-robin across seeds — preserve that behavior).

Commit: `feat(cases): expand and verify Wikipedia seed categories`

### A1b. Parallel curated-seed extraction (tech / stalled-program JSON)

Files: `pipeline/ingest_cases.py` (`run_from_seed`), `pipeline/run.py` (`--seed-workers`).

Curated rows in `data/seed_cancelled_programs.json` are independent Sonnet JSON
extractions — safe to run concurrently. Implementation: `ThreadPoolExecutor` for
`ask_role("extract", ...)`, single lock for validate / fuzzy dedupe / ledger +
`case_candidates.json` flush after each merged row (same crash-safety as the
sequential path). Default worker count: env `THREADLINE_SEED_WORKERS` or `4`
(clamp 1–32). CLI: `python -m pipeline.ingest_cases --seed-file … --seed-workers N`
and `python -m pipeline.run --cases-github --seed-workers N`.

Verify: `THREADLINE_SEED_WORKERS=1 python3 -m pytest tests/test_ingest_cases.py -q`
(see `TestRunFromSeedParallel`); optional live smoke with `--seed-workers 2`
on a small test seed file.

Commit: `feat(cases): parallel LLM extract for curated seed programs`

### A2. Haiku dedupe tiebreak for the fuzzy zone

File: `pipeline/ingest_cases.py`.

Current `_is_dup(title, existing)` returns True at `SequenceMatcher` ratio
≥ 0.82. Add a gray zone: if best ratio is in `[0.60, 0.82)`, ask Haiku.

1. Add prompt constant:
   ```python
   DEDUPE_PROMPT = """Are these two names the SAME stalled project/technology effort,
   or different ones?
   A: {a}
   B: {b}
   Reply with exactly one word: SAME or DIFFERENT."""
   ```
2. Rewrite `_is_dup(title, existing)` → `_is_dup(title, existing) -> bool`:
   compute `best = max(ratio)` and `best_match`; ratio ≥ 0.82 → True;
   ratio < 0.60 → False; else return
   `llm.ask(GATE_MODEL, DEDUPE_PROMPT.format(a=title, b=best_match), 5)
   .upper().startswith("S")`.
3. Wrap the LLM call in try/except; on exception fall back to `best >= 0.82`
   (never crash the run on a dedupe call).
4. Verify: `python3 - <<'EOF'` quick check that exact dup and unrelated title
   behave as before without LLM calls (monkeypatch `llm.ask` to raise).

Commit: `feat(cases): Haiku tiebreak for fuzzy-zone dedupe`

### A3. Unit tests for case mining

New file: `tests/test_ingest_cases.py` (pytest exists — see `.pytest_cache`;
follow the style of existing tests in `tests/`).

Cover, with NO network and NO LLM (monkeypatch `llm.ask` and `_api`):
1. `_validate`: rejects missing keys; rejects unknown `blockerType`; clamps
   score to [30, 45]; forces `status="stalled"`, `unlock=""`, `now=""`;
   dedupes id collisions (`base` → `base2`); trims `impact`/`diff` shapes.
2. `_is_dup`: identical normalized titles → True; unrelated → False.
3. `discover` interleaving: monkeypatch `_category_members` to return two fake
   seeds with pages `[a1,a2,a3]` / `[b1,b2]`; assert order `a1,b1,a2,b2,a3`
   and that ledger-listed pages are excluded.
4. Run: `python3 -m pytest tests/ -q` — all green.

Commit: `test(cases): validation, dedupe, and discovery interleave`

### A4. review_cases edit-validation

File: `pipeline/review_cases.py`. After `[e]dit`, the edited JSON is accepted
blindly. Import `_validate` from `ingest_cases` plus the taxonomy, and after a
successful edit run `_validate(edited, tax, used_ids)`; if it returns an error,
print it and keep the original. `used_ids` = ids in cases.json + other
candidates (exclude the record being edited).

Verify: edit a candidate, set `"blockerType": "Bogus"` → tool prints the
rejection and keeps the original.

Commit: `fix(review): validate edited candidates against case schema`

---

## Phase B — arXiv harvest recovery

Background: on 2026-06-12, 202 papers were ingested but a `make demo` wiped the
146 still-pending papers and 50 extracted capabilities before correlation. All
202 ids remain in `data/seen_ids.json`, so ingest skips them.

### B1. Recovery script

New file: `pipeline/recover_seen.py`:
```python
"""Remove arXiv ids from seen_ids.json so the next live run re-pulls them.
Fixture ids (fix.*) are kept. Run ONLY when intentionally reprocessing."""
```
Logic: load `data/seen_ids.json`, keep only ids starting with `"fix."`, write
back sorted, print how many were removed. Mirror `pipeline/demo_reset.py`'s
style.

Verify: run it, check `python3 -c "import json; print(len(json.load(open('data/seen_ids.json'))))"`
drops to 5, then run `git checkout -- data/seen_ids.json` IF the user has not
asked for the recovery yet (the script existing ≠ permission to lose the
ledger).

Commit: `feat: recover_seen script to re-queue wiped arXiv harvest`

### B2. Execute recovery (ASK THE USER FIRST — burns quota)

Only with explicit user go-ahead:
1. `python3 -m pipeline.recover_seen`
2. `python3 -u -m pipeline.run --judge --extract-limit 25` repeatedly (each
   pass extracts ≤25 papers then correlates + rebuilds site; rerun until
   `data/inbox.json` is empty). If a pass aborts with a session-limit message,
   wait for the printed reset time and rerun — progress is preserved.

---

## Phase C — Site: mined-case provenance

File: `site/index.html` (and `site/data.js` via build).

Accepted mined cases carry an extra `source_url` key (hand-curated cases do
not). In the case detail view (find where `blurb` / `then` / `blocker` are
rendered from `window.THREADLINE_DATA.cases`):

1. If `case.source_url` is truthy, render a small link
   `<a class="case-src" href="{source_url}" target="_blank" rel="noopener">source: Wikipedia ↗</a>`
   near the era/status line. Match existing CSS conventions in the file; add a
   `.case-src` rule consistent with the muted/secondary text style already used.
2. No build_site change needed — it passes whole case objects through.
3. Verify: append a temp `"source_url"` to one case in `data/cases.json`, run
   `make site`, open `site/index.html`, link renders and is absent for other
   cases; then revert the temp edit and rebuild.

Commit: `feat(ui): show Wikipedia source link on mined cases`

---

## Phase D — Operations & cadence

### D1. `make week` target

File: `Makefile`. Add:
```make
week:
	python3 -m pipeline.run --judge --extract-limit 25
	python3 -m pipeline.ingest_cases --max-pages 15
```
Add to `.PHONY` and `help` text ("weekly: small arXiv pass + case mining").

Commit: `feat: weekly make target for routine harvesting`

### D2. README refresh

File: `README.md`. Ensure it documents: the two ingest sides (arXiv papers,
Wikipedia cases), the review flow (`make cases` → `make review`), LLM backend
selection (`.env` API key vs `claude` CLI), and a pointer to `HANDOFF.md` for
agents. Keep it short; link to CLAUDE.md for command tables.

Commit: `docs: README covers case mining and review flow`

---

## Phase E — Final QA checklist

Run in order; all must pass:

1. `python3 -m pytest tests/ -q` — green.
2. `python3 -m pipeline.ingest_cases --discover-only --max-pages 10` — lists
   pages from ≥3 different seed domains, no traceback.
3. `make demo` — ONLY if inbox/extracted hold no live items (ground rule 5);
   completes and rewrites `site/data.js`.
4. `make site` — `site/data.js` starts with `window.THREADLINE_DATA = {` and
   `meta.schema_version` is 1.
5. Open `site/index.html` — cases render, signals list renders, no console
   errors.
6. `git status` clean; `HANDOFF.md` Current State + Session Log updated.

---

## Out of scope (do NOT build unless the user asks)

- Auto-publishing mined cases, auto-accept thresholds.
- New data stores/databases; everything stays JSON-in-repo for v0.
- Changing signal schema (v1 is frozen — coordinate via HANDOFF.md first).
- Bio/medical/cyber case categories (explicitly excluded from mining).
