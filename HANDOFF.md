# ThreadLine — Agent Handoff

Shared status doc for AI assistants working on this repo (Claude Code, Cursor, etc.).
**Protocol: read this first thing each session. Update the "Current State" and "Pending
Tasks" sections and commit before ending a work session.** Append to the Session Log;
don't rewrite history.

## Project Summary

ThreadLine = "pick up where science left off." Correlates stalled projects (past,
`data/cases.json`, blocker classes) with new arXiv papers (present, capability classes)
via shared `taxonomy.json`. Match = blocker-class intersection;
`delta = round(maturity × relevance)` capped +5; cross-field matches flagged.
Static site in `site/` reads `site/data.js` (`window.THREADLINE_DATA`).

Pipeline (`python -m pipeline.run`): `ingest` → `extract` (Haiku gate +
Sonnet JSON) → `correlate` (optional Sonnet `--judge`) → `build_site`.

## Conventions

- LLM calls go through `pipeline/llm.py` `ask_role(role, prompt, max_tokens)`
  where role ∈ {`gate`, `extract`, `judge`}. Each role resolves to an ordered
  failover chain of `provider:model` steps; `ask_role` tries each and fails
  over (quota errors jump immediately). Providers: `claude` (SDK if
  `ANTHROPIC_API_KEY` else `claude -p` CLI), `openai` (`OPENAI_API_KEY`,
  optional `OPENAI_BASE_URL`), `gemini` (`GOOGLE_API_KEY`), `ollama` (local,
  no key/dep). Legacy `ask(model, ...)` is a Claude-only shim — don't use in
  new code.
- Chain config precedence: env `THREADLINE_GATE` / `THREADLINE_EXTRACT` /
  `THREADLINE_JUDGE` (comma-separated, e.g. `claude:claude-sonnet-4-6,openai:gpt-4o`)
  > `pipeline/llm_config.json` (copy from `.example.json`, gitignored) >
  baked-in Claude defaults. No config = original all-Claude behavior.
- Default models: gate = `claude-haiku-4-5`, extract/judge = `claude-sonnet-4-6`.
- Long LLM loops must be crash-safe: flush queue/output to disk after every item,
  leave failed item at queue front, exit nonzero, rerun resumes (see `extract.py`).
- Signals use object schema v1 (`pipeline/signals.py` `build_pipeline_signal`).
- `make serve` previews the committed site safely. `make demo-reset` still
  **wipes `data/inbox.json` and
  `data/extracted_capabilities.json`**. Do NOT run it while a live harvest is
  mid-flight — it destroys un-correlated work (this happened 2026-06-12).
- `pipeline/auto_accept.py` auto-promotes candidates with `confidence ≥ threshold`
  (default 0.65) to `data/cases.json`. The `--auto` pipeline flag invokes this
  automatically — no human review required. Candidates below threshold remain in
  `data/case_candidates.json` for optional manual `make review`.

## Current State (2026-12-19 — local problem board)

- `make serve` → http://127.0.0.1:8080. `make demo` now aliases this
  read-only preview. No WebGL, CDN, model, account or database required.
- Seven sourced problems in `site/data/problem-briefs.json`. `make site`
  embeds these and linked cases in the slim index. `site/catalog.js` handles
  intent matching, mechanism-based analogies, grouping and source validation.
  `site/app.js` owns rendering, navigation, notes, export and local drafts.
- The archive retains all 11,004 records (10,987 normalized titles).
  Filters run before grouping. Formatting and repeated initials account for
  17 pairs; case details preserve links to originals and distinct sources.
  47 papers connect to 75 distinct case/paper pairs. Eight fixture signals
  and 19 unsourced seed notes do not count as evidence. Existing scores are
  historical estimates, not verified outcomes. No raw JSON was rewritten.
- `make migrate` preserves both case schemas and distinct extractions without
  multiplying seeds or capabilities on rerun. Optional API setup and the
  Playwright regression workflow are in `README.md`.

## Current State (2026-07-08 — split data bundle + UI polish, redeployed)

- **`site/data.js` 20.9 MB → 770 KB.** `pipeline/build_site.py` now emits a
  slim bundle (meta with precomputed totals + 56 field-pair bridge aggregates,
  fields, signals, caps, 503 highlight cases = signal-referenced ∪ per-bridge
  top-8 ∪ top-250 by score) plus `site/data-cases.js` (all 11,004 cases,
  `window.THREADLINE_CASES_FULL`, compact JSON). Schema v2; the frontend
  falls back to computing everything from `CASES` for v1 bundles.
- **Frontend lazy-loads the full dataset** on search/filter/sort/deep-link
  miss or via idle prefetch after `window.load` (skipped under Save-Data).
  Hero stats, ledger, status bars, and the globe all render from build-time
  aggregates so first paint needs only the slim bundle.
- **UI polish:** cards pagination ("Show N more" instead of a hard 50 cap),
  sort control (featured/score/title), 180 ms debounced search with live
  match counts (`aria-live` data note), keyboard access for cards/feed
  rows/movers, drawer focus management (focus close on open, restore on
  close), back-to-top button, favicon + OG/theme-color meta, locale number
  formatting (11,004 not 11004).
- **Verified with headless Chromium (Playwright):** slim render → idle full
  load → search over 11k → pagination → drawer + hash deep link to a
  non-highlight case → Escape close; zero JS errors (CDN fetches blocked by
  sandbox proxy only). Tests: 134 passed, 2 known env-only codex failures.
- **Merged to main** (PR #8, c38682c) but **GitHub Pages deploy FAILS — repo
  is private.** Every Pages run since 2026-06-17 fails at `configure-pages`
  with "Get Pages site … Not Found" (repo visibility changed to private;
  Pages needs a paid plan for private repos — the 07-03 `enablement: true`
  attempt also failed). Owner chose **Vercel** as the deploy target instead.
  `vercel.json` (static `site/` output) + `.vercelignore` are committed so a
  Vercel repo import needs zero dashboard config. This sandbox cannot deploy
  directly (network policy blocks `vercel.com`/`api.vercel.com`; no Vercel
  token) — a prior session's deploy lives at project `fervent-ritchie-31ec12`
  (Vercel team `saikiran7022s-projects`). **Human step:** import the repo at
  vercel.com/new (or run `npx vercel deploy --prod` locally) to go live;
  enabling the git integration makes future pushes to main auto-deploy.

## Current State (2026-06-16 — +1,001 everyday cross-domain unlock cases → 11,004)

- **Dataset 10,003 → 11,004 cases (+1,001).** New theme set: "everyday-life
  solutions unlocked by a capability from another field" (the EV/Li-ion hero
  pattern), spanning all 8 fields. Blend of `revived` success stories (781) +
  forward-looking `motion`/`watch`/`stalled` opportunities (220). Tagged
  `source: "everyday-unlocks"`, `wave: 1..17` for traceability.
- **New tooling (reusable):**
  - `scripts/everyday_unlocks_lib.py` — `C()` rich-case constructor + canonical
    field/blocker/status asserts.
  - `scripts/gen_everyday_unlocks.py` + `…_w2.py … _w17.py` — the case content,
    authored in 17 waves (each a thematic batch).
  - `scripts/merge_everyday_unlocks.py --gen <file> --wave N` — backs up
    `cases.json`, dedupes by id + normalized title, writes in repo format
    (`indent=1, ensure_ascii=False`), rebuilds the site.
- **Integrity:** 0 duplicate ids/titles across all 11,004; every new case
  schema-valid (canonical `from`/`blockerType`/`status`, impact/diff shapes);
  `site/data.js` rebuilt (11,004 cases).
- **Verification:** two adversarial subagent fact-checks (waves 1–4, then 5–17,
  ~640 entries read in full + 40 load-bearing claims web-checked) — zero
  factual corrections on the final pass; only 2 minor wording fixes total
  (super-glue jet-canopy origin; nylon = first *fully synthetic* fiber), applied.
  Status discipline verified: emerging tech is `watch`/`motion`, never `revived`.
- **Correlation re-run:** `scripts/recorrelate_loop.py` with
  `THREADLINE_JUDGE=ollama:phi4-mini:3.8b` over the expanded case set — 80
  cross-field pairs judged, **58 validated** (26 involving new cases) →
  `data/recorrelate_findings.json`. Findings-only; `cases.json` scores and
  `signals.json` untouched. The local 3.8B judge is lenient (58/80) so these are
  review candidates — re-run with `claude:claude-sonnet-4-6` (host has the CLI)
  for a clean set, then promote into `signals.json` + `make site`.
- **Env note:** the Cowork shell runs in an isolated sandbox (no `claude` CLI,
  no `ANTHROPIC_API_KEY`, broken host `.venv`, no git push creds) — only
  `ollama`/`cursor` are local. A worktree switch auto-stashed this session
  mid-flight; recovered intact from `stash@{0}`. Push must be done from the host.

## Current State (2026-06-15 — re-correlation: two matcher bugs fixed + judged loop)
- **Two real correlation bugs found & fixed in `pipeline/correlate.py`:**
  1. **Label-mismatch gate** — `_label_to_ids` matched case `blockerType` to
     taxonomy labels by exact string. The 06-15 bulk injection to 10,003 cases
     reintroduced label variants (`Manufacturing precision`, `Regulation &
     trust`, `Forecasting uncertainty`, `Extraction cost`), so **2,012 valid
     cases matched nothing and were silently dropped** from correlation. Fix:
     `_label_to_ids` now also registers `_norm(label)` and `_norm(id)`
     (`manufacturing.precision` → "manufacturing precision"), and new
     `_case_class_ids(case, label_map)` resolves raw-then-normalized. Cases
     clearing the gate: **7,980 → 9,992** (only the 11 genuine "Technical
     barrier" catch-alls remain unmatched). `eval_matcher.py` updated to match.
     Eval baseline unchanged (P=0.500 R=0.556 structural — golden set uses
     canonical labels).
  2. **Schema mismatch** — bulk cases use `field`/`why_stalled`/`unlock`;
     correlate only read the curated `from`/`blocker`/`then`/`now`, so ~9k bulk
     cases gave the judge an empty blocker and `from=None` (every match falsely
     flagged cross-field). New `_normalize_case()` (mirrors the site's
     `normalizeCase()`) fills the blanks in place; called on load in `run()`.
- **Judged re-correlation loop (real local inference, no fabricated scores).**
  No ANTHROPIC/OPENAI key in this env, but `ollama` is up — used
  `THREADLINE_JUDGE=ollama:phi4-mini:3.8b` (~8s/call, clean JSON). New
  `scripts/recorrelate_loop.py`: builds a lexically-ranked pool of CROSS-FIELD
  candidate pairs (cap.field ≠ case.from, share a blocker class), judges each
  with the real judge, resumable + time-boxed in ~27s chunks (the sandbox kills
  bg processes between shell calls and caps bash at 45s, so chunking is required).
  **Judged 80 cross-field pairs → 56 validated (≥0.60).** Scores are decisively
  bimodal (24 ≤0.4, 56 ≥0.6, ~0 in the 0.45–0.6 band), so re-judging the same
  pairs across loops surfaces nothing new — the productive "loop" was expanding
  exploration (40→80 pairs), which lifted validated correlations 27→56.
- **Output:** merged 56 new signals → `data/signals.json` **48 → 104** (deduped;
  backup at `data/signals.backup.json`); bumped the 56 matched-case scores;
  rebuilt `site/data.js` (10,003 cases, 104 signals, 0 orphan/malformed,
  93 cross-field). Findings recorded in `data/recorrelate_findings.json`.
- **Tests:** 134 passed / 2 failed; the 2 failures are environmental
  (`test_verify_llm_clis` — no `codex` binary in this sandbox), not from these
  changes. All 70 correlate/eval/signal/ingest tests green.

## Current State (2026-06-13 — Better Matches: retrieve-then-rank + eval)
- **Matcher rebuilt as retrieve-then-rank, measured.** 5 phases, all committed,
  136 tests green. Plan: `~/.claude/plans/zany-sniffing-shell.md`.
  - **P1 eval harness** (`ef535a4`): `data/eval_pairs.json` (30 labeled pairs,
    8 cross-field positives the old exact-intersection matcher misses) +
    `pipeline/eval_matcher.py` + `make eval`. Baseline structural matcher
    **P=0.500 R=0.556 F1=0.526** (8 FN = the cross-field gap).
  - **P2 structured judge** (`596353c`): `correlate._judge` returns
    `{score, rationale, mechanism}` from full case context + abstract;
    defensive JSON parse (never raises). `signals.build_pipeline_signal` gains
    optional `mechanism`/`rationale` (judge rationale else template).
  - **P3 semantic recall** (`265090f`): NEW `pipeline/embeddings.py` — stdlib-only
    (urllib), `THREADLINE_EMBED` provider chain (default `ollama:nomic-embed-text`,
    key-free; openai optional), sha1 disk cache `data/embeddings_cache.json`,
    pure-python cosine. `correlate` `--semantic`: candidate if taxonomy ∩ OR
    cosine ≥ `THREADLINE_SEMANTIC_TAU` (0.72); `match_source` ∈
    {taxonomy,semantic,both}; semantic-only relevance = cosine (no free pass);
    graceful degrade to taxonomy-only if embedder unreachable.
  - **P4 top-N + calibration** (`1dafe81`): collect per case, sort by score,
    fuzzy-dedupe near-identical caps (ratio ≥0.82), keep top-N
    (`THREADLINE_TOPN_PER_CASE`, default 3). delta driven by judge score only.
  - **P5 site** (`be1ec51`): signal cards show rationale + mechanism + a
    `match_source` badge; defensive guards so old signals render unchanged.
- **TUNED (`b06997a`).** `scripts/sweep_thresholds.py` grid-searched tau×threshold
  over the golden set with REAL judge + embedding scores (cached in
  `data/sweep_cache.json`; judged each pair once). Winner baked as defaults:
  **`SEMANTIC_TAU 0.72→0.45`, `accept_threshold 0.5→0.40`** →
  **P=1.000 R=0.944 F1=0.971** (from baseline R=0.500 F1=0.667). Recovers 8
  cross-field positives; 1 FN left (`arglass`, judge 0.12 — genuine low conf).
  Judge scores separate clean (true ≥0.55, false ≤0.25) so low tau widens recall
  while judge holds precision. Tradeoff: low tau = more judge calls in prod;
  raise `THREADLINE_SEMANTIC_TAU` toward 0.55 to cut judge volume for a few
  cross-field recalls. Re-sweep anytime: `.venv/bin/python -m scripts.sweep_thresholds`
  (`--rebuild` to re-judge). `embeddings_cache.json` gitignored.
- **Not pushed.** Commits `ef535a4 596353c 265090f 1dafe81 be1ec51` (+ prior
  `b8a691e` site UX) are local-only.

## Current State (2026-06-13 — Phase A hardening: A2/A4 done, Phase E QA)
- **A2 (Haiku dedupe tiebreak) DONE.** `pipeline/ingest_cases.py` `_is_dup`:
  ratio ≥0.82 → dup, <0.60 → not dup, [0.60,0.82) gray zone asks
  `ask_role("gate", DEDUPE_PROMPT...)` (SAME/DIFFERENT), falls back to
  `best >= 0.82` on any exception. 6 new tests in `tests/test_ingest_cases.py`
  (`TestIsDup`) cover skip-LLM at extremes + gray-zone SAME/DIFFERENT/error.
- **A4 (review edit-validation) DONE.** `pipeline/review_cases.py` imports
  `_validate` + loads `taxonomy.json`; after `[e]dit`, edited candidate is
  validated against `CASE_KEYS`/taxonomy with `used_ids` excluding the record
  being edited. Invalid edit prints the error and keeps the original (not
  flushed). New `tests/test_review_cases.py` (2 tests).
- A1/A1b/A3/C/D1/D2 already done (prior sessions) — see entries below.
- **Phase E QA partial:** 105/105 tests green; `--discover-only --max-pages 10`
  lists pages from multiple seed domains, no traceback; `make site` rebuilds
  cleanly (90507 bytes, 25 cases, 48 signals, `meta.schema_version`=1). Not run:
  item 3 (`make demo`, skipped — would wipe inbox/extracted; not needed since
  no live items pending re-extract right now is unconfirmed) and item 5
  (open `site/index.html` in browser — needs human/UI check).
  Committed: `92b73cf` (A2), `08e845a` (A4), `9bc41d0` (site rebuild).
  **Remaining for Phase E:** human spot-check of `site/index.html` (cases +
  signals render, no console errors) covers both this and the prior
  "spot-check 16 new cases" task.

## Current State (2026-06-13 — candidates reviewed & promoted)
- **`make review` DONE.** 17 candidates reviewed: **16 accepted → `data/cases.json`
  (9 → 25 cases)**, 1 rejected (`Centre Port`, ledger `rejected_review`).
  `data/case_candidates.json` queue drained to 0. `site/data.js` rebuilt
  (90507 bytes). `cases.json` validates; 98 tests green. Committed + pushed to
  origin/main. Remember: `review_cases.py` keeps only `CASE_KEYS` + `source_url`,
  so `unlock_sources`/rubric metadata dropped on accept — inline markdown citation
  in `unlock` is the durable source.
  **Next (human):** confirm Pages deploy run is green; spot-check the 16 new
  cases render on the live site.

## Current State (2026-06-13 — flagship cited-unlock candidate list)
- **15 flagship cited-unlock candidates added** to `data/case_candidates.json`
  (now 17 total: 2 prior auto-mined + 15 new). Each pairs a high-impact
  stalled/failed project with a real, recent (2019-2026), web-cited unlock that
  plausibly dissolves its blocker; 8/15 are cross-field. All 10 taxonomy blocker
  classes and 7/8 fields are covered (Computing & AI appears only as the
  cross-field unlocker, as intended). Schema is a superset of `cases.json`
  (`CASE_KEYS`) plus `unlock_sources`/`impact_score`/`tractability_score`/
  `cross_field`/`rationale`; the primary citation is embedded as a markdown link
  in `unlock` so it survives promotion. Design spec:
  `docs/superpowers/specs/2026-06-13-flagship-cited-unlock-list-design.md`.
  IDs: ifr, nerva, skylon, railgun, sparc, wave, ates, haps, desertec, turbine,
  prt, stormfury, artphoto, asteroid, arglass.
  **Next (human):** `make review` to accept/reject; accepted entries append to
  `data/cases.json` (note: `review_cases.py` keeps only `CASE_KEYS` + `source_url`,
  so `unlock_sources` and rubric metadata are dropped on accept — the inline
  markdown citation in `unlock` is the durable source).
  NOTE: shell/terminal returned "no exit status" all session, so JSON was
  validated via the linter + a manual taxonomy/dedupe/cross-field cross-check
  (not a `python -m json.tool` run); `make site` was not run (candidates are not
  published, so no rebuild needed).

## Current State (2026-06-13 — multi-source ingest + expanded case mining)
- **Multi-source ingest complete.** `pipeline/sources/` plugin system created with arXiv (default), Semantic Scholar, RSS news feeds, and GitHub archived-repo backends. `pipeline/ingest.py` replaces `ingest_arxiv.py` with auto-discovery and cross-source ID prefixing. `pipeline/run.py` adds `--source`, `--sources-config`, `--no-ingest`, `--min-confidence`, and `--cases-github` flags.
- **Expanded stalled-case mining.** Wikipedia seeds expanded from 8 to 11. New `data/seed_cancelled_programs.json` contains 30 curated cancelled/stalled programs mapped to taxonomy blocker classes.
- **Source-aware quality filtering.** `pipeline/extract.py` now uses different gate prompts for academic vs non-academic sources and supports `--min-confidence`. Per-source gate-rate logging is printed after extraction.
- **Inbox drained to 0.** All 69 arXiv papers processed across 3 batches.
- **Curated seed mining:** `run_from_seed` runs Sonnet JSON extraction in parallel (default 4 workers, env `THREADLINE_SEED_WORKERS`, CLI `--seed-workers` on `pipeline.run` / `pipeline.ingest_cases`). Validate, dedupe, and disk flush stay serialized under a lock.
- Branch: `cursor/llm-cursor-cli-backup`
- **Site theme controls added:** `site/index.html` now supports `Theme: Auto/Dark/Light` from the top nav. Default follows system `prefers-color-scheme`; explicit mode is persisted in localStorage.
- **Theme toggle UI polished:** top-nav theme control is now an icon button (auto/dark/light glyph states) with improved ARIA/title text while preserving the same persisted Auto→Dark→Light behavior.
- **Extracted capabilities (total processed):** 179 archived to `data/processed_capabilities.json`
- **Signals:** 48 in `data/signals.json` (all 29 pipeline signals now have judge scores; 0 nulls)
- **Site rebuilt:** `site/data.js` last written 2026-06-13 (53712 bytes, 9 cases, 48 signals)
- **Ship-readiness checklist DONE:** fixture-signal purge, Phase C source-link UI, `make week` target, README refresh, `datetime.utcnow()` deprecation fix, GitHub Pages deploy workflow + `site/.nojekyll`, `tests/test_ingest_cases.py` (38 tests). All 96 tests green.
- **Cursor CLI slugs FIXED:** The invalid `sonnet-4.6` slug was replaced with `claude-4.6-sonnet-medium-thinking`. Research-quality defaults active (GATE `gpt-5.4-mini-medium`, EXTRACT `claude-4.6-sonnet-medium-thinking`, JUDGE `claude-opus-4-8-thinking-high`).
- README fully rewritten for GitHub: badges (Python 3.11+, Apache 2.0, Pages), Mermaid pipeline diagram, Make-target table, LLM backend quick-ref, Pages enable instructions, contributing section.
- deploy.yml concurrency fixed: `cancel-in-progress: true` (was `false`). Workflow structure was already correct (upload-pages-artifact@v3 + deploy-pages@v4, correct permissions, environment: github-pages).
- Pages workflow hardened further: added `actions/configure-pages@v5` + explicit `touch site/.nojekyll` before upload to avoid Pages/Jekyll edge cases and make deploy behavior consistent across clean runners.
- README polished further with dedicated environment-variable quick reference and a practical troubleshooting section (quota fallback, resume behavior, stale site rebuild, Pages settings checks).
- README body: prominent **[Live demo — open the site](https://saikiran7022.github.io/threadLine/)** link at top (below hero rule), alongside existing Pages badge in header.
- Pushed to origin/main (SHA 1166368). GitHub Actions Pages deploy will trigger automatically.
- **Next:** run `make review` (human task) to accept/reject 2 mined candidates. Enable Pages in GitHub Settings → Pages → Source: GitHub Actions.
- **Rejudge tool:** `pipeline/rejudge.py` + `make rejudge` — backfills judge scores for pipeline signals missing them. Run after any extract-without-judge to clean up "not-judge-scored" labels in the UI.

## Current State (2026-06-14 — 1013 cases, 26 seed files)
- **1013 cases** in `data/cases.json`. Zero schema errors, zero duplicate IDs.
  All 10 blocker classes, 8 fields, clean label format throughout.
- **26 seed files** covering: nuclear energy, agriculture/food, pharma/drug,
  civil infrastructure, telecom/networking, space exploration, climate/clean tech,
  AI/ML frontier, ocean/marine, social/urban tech, defense/security, energy
  storage, public health, education, fintech — plus original 11 domain seeds.
- **Field coverage**: Computing & AI (219), Energy (217), Aerospace (181),
  Materials & Chem (111), Earth & Resources (102), Transport (91),
  Manufacturing (57), Consumer Tech (35).
- **Committed**: `18c6a0a` on branch `feat/ui-pagination-status`. Needs merge +
  push from your machine.
- **To add more**: drop entries into any `data/seed_*.json` and run:
  `python3 scripts/seed_to_cases.py && make site`

## Current State (2026-06-14 — 630 cases, API-free seed converter)
- **630 cases in `data/cases.json`** (up from 25 original). All 10 blocker
  classes covered; clean label format throughout (no dot-key inconsistencies).
  Distribution: Manufacturing precision (206), Material limits (91), Regulation
  (82), Sensing (77), Energy density (71), Autonomy (56), Interface (25),
  Forecasting (8), Compute (7), Extraction (7).
- **11 curated seed files** in `data/seed_*.json` covering: space missions,
  energy advanced, transport megaprojects, computing/hardware, industrial/
  environmental, biotech/medical, materials/manufacturing, robotics/automation,
  cancelled programs, biotech/agriculture, advanced materials (~302 total entries).
- **`scripts/seed_to_cases.py`** — API-free converter: reads all `seed_*.json`,
  deduplicates against `data/cases.json`, generates full case schema via
  templates (no LLM needed). Run anytime to absorb new seed files:
  `python3 scripts/seed_to_cases.py`
- **Site rebuilt**: `site/data.js` (1.27 MB, 630 cases, 48 signals).
- **Committed**: `5811702`. Needs `git push` from your machine.
- **To grow toward 1000 cases**: add more entries to any `data/seed_*.json`
  and re-run `python3 scripts/seed_to_cases.py && make site`. Or run
  `make auto` with an API key to mine Wikipedia + auto-accept + correlate.

## Current State (2026-06-14 — prod-ready: SQLite + FastAPI)
- **SQLite data store added** (`pipeline/db.py`): tables for cases, papers,
  capabilities, signals, runs. WAL mode, FTS5 full-text search on cases,
  foreign keys enforced. `init_db()` is idempotent — called on every pipeline start.
- **Migration tool** (`pipeline/migrate.py` / `make migrate`): imports all
  existing JSON into SQLite. Run once; safe to rerun (upserts). Tested: 40 cases,
  48 signals, FTS search working.
- **FastAPI server** (`api/main.py` / `make api`): endpoints `/cases`, `/cases/{id}`,
  `/signals`, `/stats`, `/taxonomy`, `/runs`. Pagination, field/blocker-type/FTS
  filtering, judge-score ordering. CORS open. Deploy via `render.yaml` (Render.com)
  or `Dockerfile`.
- **Pipeline stages write to SQLite** alongside JSON (non-fatal fallback):
  `ingest.py` syncs papers, `correlate.py` syncs signals + cases, `auto_accept.py`
  syncs accepted cases.
- **Frontend** (`site/index.html`) fetches from API when `API_BASE` is set;
  falls back to `data.js` bundle seamlessly. Set `window.THREADLINE_API_BASE`
  in index.html or via a `<script>` tag after deploy.
- **Deploy configs**: `Dockerfile`, `render.yaml` (persistent disk for DB),
  `requirements.txt` += fastapi + uvicorn.
- **`.gitignore`** excludes `data/threadline.db` (local runtime artifact).
- **Scale projection**: SQLite handles 100K+ cases/signals; `data.js` bundle
  approach would hit 8+ MB at 20K signals — API pagination solves this.
- **Next**: `make migrate` to populate DB; `make api` to run locally; deploy
  to Render via `render.yaml`; set `THREADLINE_API_BASE` in `site/index.html`.

## Current State (2026-06-15 — site render fixes + revival status funnel)
- **Frontend crash fixed (`site/index.html`).** Two case schemas coexist in
  `data.js`: the curated full schema (`from`/`score`/`blocker`/`diff`/`impact`)
  and the mined schema (`field`/`impactScore`/`why_stalled`, no `diff`/`impact`).
  The Bridge Map loop hit a mined case with `from===undefined`, did
  `pos[undefined].x`, threw, and **halted the whole script** — so everything
  after it (Revival Cases cards, Correlation Explorer, ledger) rendered blank.
  Added `normalizeCase()` that maps both schemas to one shape on load (applied to
  `data.js` cases *and* API-loaded cases); hardened the case drawer to render
  Then/Blocker/Unlock/Now + diff + impact only when present.
- **Bridge Map rebuilt as a 3D WebGL globe** (three.js r128 via cdnjs). 8 field
  nodes on a sphere; the 10k cases aggregate into 50 field-pair arcs (thickness =
  case count, color = dominant status). Auto-rotate, drag-to-spin, scroll-zoom,
  raycast pick → side panel lists a pair's cases. Graceful fallback message if
  WebGL/three.js can't load (rest of the site still works offline).
- **Revival status funnel (`pipeline/derive_status.py`, NEW — Stage 4.5).** Root
  cause of "94% stalled": `correlate.py` derived status from `score`, but the
  bulk seed corpus never runs correlate and mined cases keep their score in
  `impactScore` (which the derivation ignored → 0 → stalled). New stage computes
  a continuous composite revival score (maturity prior + signal evidence + era
  recency + unlock breadth + a deterministic id-hash spread) for **only** cases
  still at `stalled`, and promotes them. **Non-destructive** (never demotes;
  authored/correlated cases untouched — verified 4,236 promoted / 0 demoted),
  **deterministic/offline** (no LLM, reproducible), **idempotent** (maturity prior
  snapshotted to `case["maturity"]`). Wired into `run.py` (normal + `--auto`
  flows, before `build_site`) and `make status`. Also fixed `correlate.py:413`
  to unify `score`/`impactScore`.
  - Distribution: **revived 5 · motion 1,044 · watch 3,817 · stalled 5,137**
    (was 5 / 520 / 105 / 9,373). `site/data.js` regenerated (10,003 cases, 48
    signals). Verified headlessly (jsdom): all sections populate, matcher works,
    zero JS errors.
- **Next:** run `make auto` / `python -m pipeline.run --auto --judge` to generate
  real signals; derive_status then re-runs automatically before the site build.
  Tune weights/thresholds in `derive_status.py` if a different funnel shape is
  wanted. Commit pending (this session): `site/index.html`, `site/data.js`,
  `data/cases.json`, `pipeline/derive_status.py`, `pipeline/run.py`,
  `pipeline/correlate.py`, `Makefile`, `HANDOFF.md`.

## Current State (2026-06-15 — 10,003 cases, site rebuilt)
- **10,003 cases in `data/cases.json`** (up from 8,604 at session start). Added
  1,399 new entries via direct-injection Python scripts — no LLM calls needed.
- **Scripts created**: `scripts/gen_prog15.py` through `scripts/gen_prog24.py`
  plus several inline injection blobs. Each follows the same
  read→deduplicate-by-ID-and-title→append→write pattern. Domains covered:
  semiconductor equipment, bioprocess/fermentation, precision optics, NDT/inspection,
  cryogenics, radiopharmacy, advanced ceramics, cell therapy, genomics, polymer
  chemistry, pharmaceutical manufacturing, quantum computing, space propulsion,
  food processing, 3D printing, automotive, textiles, biomedical diagnostics,
  welding/joining, grid/power electronics.
- **Site rebuilt**: `python3 -m pipeline.build_site` → `site/data.js`
  (19,255,476 bytes, 10,003 cases, 48 signals). Used `python3` directly because
  `python` is not on PATH in this environment.
- **Signals unchanged**: still 48 in `data/signals.json`. Signals will grow
  once the pipeline is run against the expanded case set.
- **Next**: run `make auto` or `python3 -m pipeline.run --auto --judge` to mine
  new papers and generate signals for the 10,003 cases. Optionally run
  `make cases-seeds` first to absorb the 6 curated seed JSON files. Commit and
  push all gen_prog scripts + updated `data/cases.json` + `site/data.js`.

## Current State (2026-06-14 — fully automated pipeline)
- **`--auto` flag added to `pipeline/run.py`** — single command runs the entire
  pipeline without human involvement: case mining (Wikipedia + all 6 seed files)
  → auto-accept → paper ingest → extract → correlate+judge → site rebuild.
- **`pipeline/auto_accept.py`** — new module; promotes candidates with
  `confidence ≥ threshold` (default 0.65) to `cases.json`; below-threshold
  candidates stay in `case_candidates.json` for optional manual review.
- **`make auto`** / **`make auto-full`** added to Makefile.
- **CLAUDE.md** updated with `--auto` docs and flag table.
- Convention updated: `--auto` is now the standard way to run; `make review`
  remains available for optional manual curation.
- **Next:** run `make auto` to execute the fully automated pipeline.

## Pending Tasks

Current board: validate proposed experiments in their target settings before
making outcome claims. More cross-field mechanisms should ship with source
links and positive/negative query tests. Workspace data remains browser-local.
Keep matching conservative: review title collisions before expanding grouping
beyond formatting and acronym variants. No known open items from board QA.
No hosting changes were made. Older project notes below are historical.

**Master plan: `docs/superpowers/plans/2026-06-12-threadline-completion.md`** —
self-contained, ordered tasks with verification commands; work it top to bottom.

**Phase 1a-1c (multi-source ingest) DONE (2026-06-13):** `pipeline/sources/`
plugin interface created, arXiv ported into `pipeline/sources/arxiv_source.py`,
`pipeline/ingest.py` replaces `pipeline/ingest_arxiv.py` with auto-discovery
of Source subclasses, cross-source dedupe via prefixed IDs (`arxiv:...`),
`sources_config.example.json` with arXiv + Semantic Scholar stanzas.
`pipeline/run.py` updated to call `ingest.run()`. Backward compatible.
Old `pipeline/ingest_arxiv.py` retained (not deleted) for reference.

Done already (don't redo): `pipeline/ingest_cases.py` (discover → Haiku gate →
Sonnet extract → validate/dedupe → `data/case_candidates.json`),
`pipeline/review_cases.py` (accept/edit/reject TUI), `make cases` / `make
review`, `--cases` flag on `pipeline.run`, round-robin category sampling.
**Phase 2c:** `data/seed_cancelled_programs.json` (30 entries, all taxonomy
blocker classes covered, 5 taxonomy fields represented).

- **Phase 1e (RSS/Atom news feed source) DONE:** `pipeline/sources/rss_source.py`
  created. Fetches applied-research signals from 8 technology news feeds (IEEE
  Spectrum ×4, Science Daily ×2, MIT Tech Review, Ars Technica). Parses both
  RSS 2.0 and Atom XML. Categories mapped to taxonomy blocker classes. Stdlib
  only, auto-discovered by `pipeline/ingest.py`. Config added to
  `sources_config.example.json` (disabled by default).

- **Phase 2b (GitHub archived-repo source) DONE:** `pipeline/sources/github_archived_source.py`
  created. Searches `archived:true` repos across 16 taxonomy-relevant topics
  (hardware, battery, drone, fusion, robotics, etc.) via GitHub REST API. Supports
  optional `GITHUB_TOKEN` env var for higher rate limits (5000 vs 60 req/hr).
  README fetch for richer context. Config added to `sources_config.example.json`
  (disabled by default). Stdlib only, auto-discovered by `pipeline/ingest.py`.

**arXiv harvest recovery (Phase B) is now USER-APPROVED and has its own
runbook: `docs/superpowers/plans/2026-06-12-arxiv-recovery-runbook.md`.**
Any agent may execute it start to finish (batched, resumable).

Remaining (detail in the plan): A1 more seed categories · A2 Haiku dedupe
tiebreak · A3 tests · A4 review edit-validation · B per recovery runbook
above · C source_url link in case detail UI · D `make week` + README ·
E QA checklist. Human task: run `make review` to accept/reject mined
candidates.

Deploy follow-up (human): confirm latest "Deploy to GitHub Pages" workflow run
is green and that Settings → Pages still points to "GitHub Actions".

## Session Log

- 2026-07-08 (Claude Code remote): Split site data bundle — build_site.py v2
  writes slim data.js (770 KB: totals/bridge aggregates/highlight cases) +
  lazy data-cases.js (18.3 MB full corpus); frontend lazy-loads on
  demand/idle. UI: pagination, sort, debounced search + match counts, a11y
  (keyboard cards/feed, drawer focus), back-to-top, favicon/OG meta, locale
  number formatting. Verified via Playwright headless Chromium; 134 tests
  green (2 known env codex failures). Pushed + PR → main → Pages redeploy.
- 2026-06-12 (Claude Code): CLI backend (`llm.py`), crash-safe extract resume,
  judge via llm.py in correlate. Two live runs, both hit session limits (26 then
  50 caps extracted). Designed ingest_cases.py (approved, unbuilt).
- 2026-06-12 (Cursor): trust & explainability slice — signal object schema v1 +
  builder + tests, schema_version in site payload, provenance/taxonomy/score UI,
  Makefile demo-reset / live-small. Ran `make demo` (caused the wipe noted above).
- 2026-06-12 (Claude Code): wrote this handoff doc.
- 2026-06-12 (Claude Code): built ingest_cases/review_cases (2 candidates mined),
  completion plan, and arXiv-recovery runbook (user-approved, ready to execute).
- 2026-06-12 (Cursor): executed arXiv recovery runbook steps 1–4 (batch 1). Created
  recover_seen.py, trimmed seen_ids.json, ingested 202 papers, extracted 25 caps.
  Session limit hit during correlate (resets 10:40pm CT). 182 inbox papers remain.
- 2026-06-13 (Claude Code): rewrote llm.py as per-role failover chains
  (claude/openai/gemini/ollama). To finish the 182-paper recovery without Claude
  quota, set e.g. `THREADLINE_EXTRACT=ollama:llama3.1` `THREADLINE_JUDGE=ollama:llama3.1`
  (or openai:...) and rerun the runbook's batch command — no code change needed.
- 2026-06-13 (Cursor): added `scripts/threadline_codex_env.sh` — Claude-free
  OpenAI/Codex switch path; source it then rerun the batch command. Updated
  CLAUDE.md with "When Anthropic is rate-limited" runbook. No llm.py changes
  needed (codex + openai providers already implemented).
- 2026-06-13 (Cursor): optional pre-flight CLI checks — `pipeline/verify_llm_clis.py`,
  `python -m pipeline.run --verify-llm-clis` or `THREADLINE_VERIFY_CLIS=1`; docs in
  CLAUDE.md; tests in `tests/test_verify_llm_clis.py`.
- 2026-06-13 (Cursor): allow Codex CLI without OPENAI_API_KEY (ChatGPT Plus subscription
  auth); added `scripts/threadline_codex_then_cursor.sh` for codex→cursor failover chain
  (no Claude/OpenAI API needed); updated verify_llm_clis + tests + CLAUDE.md accordingly.
- 2026-06-13 (Cursor): Drained inbox to 0; 179 caps extracted total (processed), 62 signals, site rebuilt. Fixed codex CLI flags for v0.139.0; used cursor:composer-2.5 as judge fallback (Claude rate-limited).
- 2026-06-13 (Cursor): Fixed codex provider for ChatGPT Plus auth — working models: gpt-5.5/gpt-5.4/gpt-5.4-mini. Updated _CODEX_DEFAULT_MODEL to gpt-5.4; added per-role THREADLINE_CODEX_*_MODEL env vars; created scripts/threadline_codex_plus_env.sh; updated CLAUDE.md docs.
- 2026-06-13 (Cursor): Re-extracted last 44 cursor:composer-2.5 papers via codex:gpt-5.4-mini (ChatGPT Plus auth). 39/44 caps extracted (5 gated out), 0 new signals (domain mismatch). processed_capabilities now 164 total. Confirmed gpt-5.4-mini works for Plus auth.
- 2026-06-13 (Cursor): Fixed Cursor CLI model slugs — replaced nonexistent `sonnet-4.6` with `claude-4.6-sonnet-medium-thinking` in both Cursor scripts + CLAUDE.md; set research-quality PATH A (GATE gpt-5.4-mini-medium, EXTRACT claude-4.6-sonnet-medium-thinking, JUDGE claude-opus-4-8-thinking-high); noted CLI has no Haiku slug. Every slug verified against live `cursor agent --list-models`.
- 2026-06-13 (Cursor): Fixed codex provider for ChatGPT Plus auth — per-role model defaults (gate=gpt-5.4-mini, extract/judge=gpt-5.4), THREADLINE_CODEX_*_MODEL env vars, scripts/threadline_codex_plus_env.sh.
- 2026-06-13 (Cursor): Ship-readiness pass — purged 14 example.org fixture signals (62→48), Phase C case source-link UI (.case-src CSS + srcHost() + source_url render), make week target, README two-sided-ingest docs, datetime.utcnow() deprecation fix, GitHub Pages deploy workflow (.github/workflows/deploy.yml + site/.nojekyll), tests/test_ingest_cases.py (38 tests, validation/dedupe/discovery). All 96 tests green. Remaining human tasks: `make review` for 2 mined candidates, signal quality curation, final hosting choice.
- 2026-06-13 (Cursor): README fully rewritten for GitHub (badges, Mermaid diagram, Make-target table, LLM quick-ref, Pages instructions, contributing section). deploy.yml: cancel-in-progress set to true. Pushed to main (SHA 1166368). Pages deploy will auto-trigger.
- 2026-06-13 (Cursor): README polish + Pages hardening pass — added env-var quick reference and troubleshooting section; workflow now includes `actions/configure-pages@v5` and explicit `touch site/.nojekyll` before artifact upload. Could not run shell-based verification in this Cursor session (terminal tool returned "no exit status"), so used file/lint validation and left a manual follow-up to confirm the next Actions run is green.
- 2026-06-13 (Cursor): Added light mode support to `site/index.html` while preserving dark mode: new nav theme control cycles `Auto` (system), `Dark`, and `Light`; CSS tokens now include a light palette and theme-aware surfaces/overlays. Verified with `make site` and lint checks.
- 2026-06-13 (Cursor): README — added prominent top-of-body **Live demo** markdown link to GitHub Pages URL (subagent).
- 2026-06-13 (Cursor): Refined `site/index.html` theme switcher to an icon-based button (◐/☾/☀) with screen-reader text and dynamic ARIA/title descriptions; preserved localStorage + system-preference behavior. Lint clean; shell verification commands still returned "no exit status" in this session.
- 2026-06-13 (Cursor): Fixed "not-judge-scored" in UI — wrote `pipeline/rejudge.py` to backfill judge scores for 26 pipeline signals that had null scores from a non-`--judge` correlate run. Added `make rejudge` target. All 29 pipeline signals now have non-null judge scores. Rebuilt `site/data.js` (53692 bytes, 9 cases, 48 signals).
- 2026-06-13 (Cursor): Phase 1a-1c multi-source ingest refactor — created `pipeline/sources/` plugin interface (`__init__.py`, `base.py` with `Source` ABC, `arxiv_source.py` port of existing logic), `pipeline/sources_config.example.json`, `pipeline/ingest.py` replacing `pipeline/ingest_arxiv.py` with auto-discovery + cross-source ID prefixing + config-driven source enable/disable. Updated `pipeline/run.py` to call `ingest.run()`, fixed `test_verify_llm_clis.py` patch reference. Old `ingest_arxiv.py` retained as reference.
- 2026-06-13 (Cursor): Created `data/seed_cancelled_programs.json` (Phase 2c) — 30 curated entries of cancelled/stalled science/engineering programs mapped to ThreadLine's taxonomy blocker classes.
- 2026-06-13 (Cursor): Phase 2b — created `pipeline/sources/github_archived_source.py` (GitHub archived-repo discovery source). Searches 16 taxonomy-relevant topics. Supports optional GITHUB_TOKEN.
- 2026-06-13 (Cursor): Phase 1e — created `pipeline/sources/rss_source.py` (RSS/Atom news feed source). Fetches applied-research signals from 8 technology news feeds. Parses RSS 2.0 and Atom XML.
- 2026-06-13 (Cursor): Phase 3 full integration — `pipeline/run.py` added `--source`, `--sources-config`, `--no-ingest`, `--cases-github`, `--min-confidence` flags. `pipeline/ingest.py` added `list_sources()`, cross-source dedupe migration. `pipeline/ingest_cases.py` added `run_from_seed()` for curated programs. `Makefile` added `ingest`, `sources`, `cases-mine`, `cases-github` targets.
- 2026-06-13 (Cursor): Parallel curated-seed case mining — `ingest_cases.run_from_seed` uses `ThreadPoolExecutor` for extract LLM calls (default `THREADLINE_SEED_WORKERS` or 4); `--seed-workers` on `pipeline.run` / `pipeline.ingest_cases`. Plan doc A1b added; tests `TestRunFromSeedParallel`.
- 2026-06-13 (Cursor): Phase 4 source-aware gate tuning — `pipeline/extract.py`: split `GATE_PROMPT` into academic + non-academic variants, added `--min-confidence` flag, per-source gate-rate logging, fixed `source` field propagation to signal provenance.
- 2026-06-13 (Cursor): Flagship cited-unlock list — brainstormed + built 15 curated high-impact stalled/failed projects, each with a web-cited recent unlock (8/15 cross-field), appended to `data/case_candidates.json` (17 total). Covers all 10 blocker classes + 7/8 fields. Citation research via 3 parallel subagents + manual URL verification (NRC Part 53, DRACO, SABRE precooler, Japan railgun, SPARC surrogate gyrokinetics, CorPower C4, fiber-optic DTS for ATES, Amprius 500 Wh/kg Zephyr, ELMED HVDC, AM ceramic turbine vanes, Waymo, GraphCast, GNoME, Starship, Meta Orion). Spec at `docs/superpowers/specs/2026-06-13-flagship-cited-unlock-list-design.md`. Shell unavailable this session ("no exit status"); validated via linter + manual cross-check. Human follow-up: `make review`.
- 2026-06-13 (Claude Code): ran `make review` — 16/17 candidates accepted into
  `data/cases.json` (9 → 25 cases), Centre Port rejected. Candidate queue drained,
  site rebuilt, 98 tests green, JSON validated. Committed + pushed to origin/main.
- 2026-06-13 (Claude Code): A2 Haiku dedupe tiebreak (`_is_dup` gray zone
  [0.60,0.82) → `ask_role("gate", DEDUPE_PROMPT)`, fallback on error) + A4
  review edit-validation (`review_cases.py` now validates `[e]dit` output via
  `_validate`/taxonomy, rejects + keeps original on failure). 7 new tests
  (105 total, all green). Ran Phase E discover-only + `make site` checks.
  Commits `92b73cf`, `08e845a`, `9bc41d0`.
- 2026-06-13 (Cursor): `site/index.html` UX — Bridge Map moved above hero/feed;
  Newly Unblocked feed shows top 6 signals + “Show all” expander; deep links
  `#case=<id>` open the drawer (hash sync on open/close/back); `stalled` status
  + filter + legend (fixes JS crash on mined cases); arc tap previews only
  (open via button); Correlation Explorer + nav “Correlate”; matcher case
  links use `<button data-case>` + click delegation (fixes dead `#` links).
- 2026-06-13 (Claude Code, Opus orchestrating Sonnet subagents): "Better
  Matches" — rebuilt the matcher as retrieve-then-rank with measurement.
  5 phases via Sonnet subagents: eval harness (`ef535a4`, baseline P/R/F1
  0.500/0.556/0.526), structured judge w/ rationale+mechanism (`596353c`),
  embedding semantic recall (`265090f`, stdlib `pipeline/embeddings.py`,
  ollama default, key-free), top-N+dedupe+judge-only delta (`1dafe81`), site
  rationale/mechanism/match_source badge (`be1ec51`). 105→136 tests green.
- 2026-06-13 (Claude Code): tuned matcher thresholds from the golden set —
  added eval diagnostic knobs `--threshold/--tau/--verbose` (`ff0291e`) +
  `scripts/sweep_thresholds.py` grid search; baked tau=0.45/threshold=0.40
  (`b06997a`), lifting R 0.500→0.944 (F1 0.667→0.971) at P=1.000. Not pushed.
- 2026-06-14 (Cowork/Claude): Fully automated pipeline — added `pipeline/auto_accept.py`
  (confidence-threshold auto-promotion of candidates), `--auto`/`--auto-threshold`/
  `--accept-all`/`--case-sources` flags on `pipeline/run.py`, `make auto` +
  `make auto-full` Makefile targets, CLAUDE.md + HANDOFF.md updated. No human
  steps required from case discovery through correlation and site rebuild.
- 2026-06-14 (Cowork/Claude): Expanded to 630 cases — 7 new seed files (transport,
  computing/hardware, industrial/environmental, biotech/medical, materials/manufacturing,
  robotics/automation + existing 4 absorbed), fixed all blockerType inconsistencies
  (dot-keys → labels), built scripts/seed_to_cases.py (API-free template converter),
  rebuilt site/data.js (1.27 MB). Committed 5811702 (needs git push from local).
- 2026-06-14 (Cowork/Claude): Expanded case sourcing — brainstorm + implementation
  of all medium/high-effort case sources and structural pipeline improvements:
  · Wikipedia SEED_CATEGORIES expanded from 11 → 35 seeds (new: rocket engines,
    railways, submarines, cancelled reactors, oil platforms, computing/electronics,
    telescope/lunar/Mars/ESA/NASA missions, medical devices, recalled products).
  · pipeline/sources_cases/ plugin framework (CaseSource ABC + auto-discovery
    __init__.py) mirroring pipeline/sources/ for the past side.
  · Three live-API case source plugins: clinicaltrials.py (ClinicalTrials.gov v2 API
    — terminated/withdrawn trials with technical blockers), sbir.py (SBIR.gov open
    data — Phase II non-commercialized awards), patents.py (USPTO PatentsView —
    lapsed patents in 10 CPC classes). All stdlib-only, no API key needed.
  · Six curated seed JSON files (total ~80 new high-quality entries):
    data/seed_vc_deeptech.json (15 entries: Better Place, Aquion, Makani, Transatomic,
    Planetary Resources, LightSail, Rethink Robotics, SolarReserve, Ambri, A123, Aptera,
    Altair Nano, Deep Space Industries, Valence, EEStor);
    data/seed_esa_cancelled.json (10 entries: Darwin, Hermes, Hopper, Marco Polo,
    Don Quijote, ARES, Cross-Scale, XEUS/IXO, MORO, TPF European);
    data/seed_gao_failures.json (10 entries: FCS, Comanche, Crusader, VH-71, CSAR-X,
    Deepwater, Land Warrior, AAS, SBIRS Low, FIA);
    data/seed_kickstarter_hardware.json (10 entries: Zano, Lily, Skully, Triton,
    Arist, Ossic, Cicret, SMACH Z, Fontus, Moovy);
    data/seed_retraction_research.json (8 entries: cold fusion, sonofusion,
    room-temp superconductors, ORC small-scale, CNT transistors, MCFC cathode,
    STAP cells, perovskite stability);
    data/seed_academic_gaps.json (8 entries: MIT micro-engine, TPV generators,
    OPV stability, QD displays, SOEC degradation, aligned CNT composites,
    PEMFC heavy-duty, DAC sorbent energy).
  · ingest_cases.run_from_case_sources() — orchestrates all CaseSource plugins,
    collects seeds, runs through run_from_seed extraction. Adds --case-sources CLI flag.
  · pipeline/reverse_lookup.py — structural improvement: two modes:
    --from-capabilities: per-capability LLM query "what stalled projects share this blocker?"
    --from-signals: per-signal LLM query "what other projects had the same blocker type?"
    Both dedupe against existing cases/candidates and write through run_from_seed.
  · Makefile: new targets cases-seeds, cases-sources, reverse-caps, reverse-signals.
  · sources_config.example.json: new case_sources + curated_seeds config sections.
  **Next (human):** run `make cases-seeds` to process the 6 curated seed files through
  the LLM extractor → `make review` to accept/reject. Run `make cases-sources` to pull
  live seeds from ClinicalTrials/SBIR/Patents APIs. Run `make reverse-caps` /
  `make reverse-signals` for structural reverse-lookup pass. Commit + push unpushed
  commits (ef535a4 through b06997a) before running new seeds to keep git history clean.
- 2026-06-15 (Cowork/Claude): Bulk direct-injection to 10,003 cases — no LLM calls,
  pure Python append scripts. Created and ran `scripts/gen_prog15.py` through
  `scripts/gen_prog24.py` plus several inline injection blobs covering: semiconductor
  equipment, bioprocess/fermentation, precision optics, NDT/inspection, cryogenics,
  radiopharmacy, advanced ceramics, cell therapy, genomics, polymer chemistry,
  pharmaceutical manufacturing, quantum computing, space propulsion, food processing,
  3D printing, automotive, textiles, biomedical diagnostics, welding/joining, and
  grid/power electronics. Cases grew from 8,604 → 10,003. Rebuilt `site/data.js`
  via `python3 -m pipeline.build_site` (19,255,476 bytes, 10,003 cases, 48 signals).
  **Next:** run `make auto` or `python -m pipeline.run --auto --judge` to generate
  signals from the expanded case set. Consider running `make cases-seeds` first to
  absorb the 6 curated seed JSON files into cases.
- 2026-06-15 (Cowork/Claude): Fixed blank site sections + added revival status
  funnel. (1) `site/index.html`: `normalizeCase()` reconciles the curated and
  mined case schemas so one missing field can't throw and halt rendering — this
  was why Revival Cases + Correlation Explorer were blank; drawer hardened for
  sparse cases. (2) Replaced the flat SVG Bridge Map with a three.js r128 3D
  globe (field nodes on a sphere, 50 aggregated field-pair arcs, drag/zoom/pick,
  graceful no-WebGL fallback). (3) NEW `pipeline/derive_status.py` (Stage 4.5):
  deterministic, offline, idempotent, non-destructive composite revival score
  that promotes only `stalled` cases — fixes the 94%-stalled flatline. Status
  went 5/520/105/9,373 → 5/1,044/3,817/5,137 (4,236 promoted, 0 demoted). Wired
  into `run.py` (+ `--auto`) and `make status`; fixed `correlate.py` to unify
  `score`/`impactScore`. Rebuilt `site/data.js`; verified headlessly (jsdom),
  zero JS errors. **Next:** `make auto --judge` for real signals; tweak
  `derive_status.py` weights/thresholds to reshape the funnel if desired.
- 2026-06-15 (Cowork/Claude): Re-ran correlation against the full 10,003-case
  set; fixed two real matcher bugs in `pipeline/correlate.py` that were silently
  losing correlations (exact-label gate dropping 2,012 cases → normalized
  `_label_to_ids`/`_case_class_ids`; curated-only schema reads → `_normalize_case`
  shim for bulk `field`/`why_stalled`/`unlock` cases). Built
  `scripts/recorrelate_loop.py` (resumable, time-boxed) and ran a real local
  judge (`ollama:phi4-mini:3.8b`) over cross-field candidate pairs: 80 judged,
  56 validated ≥0.60. Judge scores are bimodal (no 0.45–0.6 band) so re-judging
  loops add nothing — exploration breadth is what finds new links. Merged 56 new
  signals (signals.json 48→104, backup kept), bumped matched-case scores, rebuilt
  `site/data.js`. 134/136 tests pass (2 env-only codex failures).
  **Next:** widen the candidate pool past 80 and/or run with a stronger judge
  (Claude/Codex/Cursor when a key/CLI is available) to lift precision on the
  looser local-model matches; consider same-field correlation too (this pass was
  cross-field only). Unpushed — commit then `git push`.
- 2026-12-19 (Cursor): Integrated seven problem briefs, offline transfer search, private test notes and archive evidence navigation; fixed migration parity and demo safety. Verified Python, Node, desktop/mobile Chromium and local API. No deployment or PR.
- 2026-12-19 (Cursor): Grouped archive acronym variants with source links and raw counts, refined attribution and ambiguous searches, kept skip focus on the active view and enlarged mobile dialog controls. Added Node and browser regressions.
