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

Pipeline (`python -m pipeline.run`): `ingest_arxiv` → `extract` (Haiku gate +
Sonnet JSON) → `correlate` (optional Sonnet `--judge`) → `build_site`.

## Conventions

- LLM calls go through `pipeline/llm.py` `ask(model, prompt, max_tokens)`.
  Backend auto-selects: `ANTHROPIC_API_KEY` (SDK) else `claude -p` CLI
  (Pro/Max subscription). Cursor sessions: set `ANTHROPIC_API_KEY` in `.env`
  (gitignored) or keep using the `claude` CLI if installed.
- Models: gate = `claude-haiku-4-5`, extract/judge = `claude-sonnet-4-6`.
- Long LLM loops must be crash-safe: flush queue/output to disk after every item,
  leave failed item at queue front, exit nonzero, rerun resumes (see `extract.py`).
- Signals use object schema v1 (`pipeline/signals.py` `build_pipeline_signal`).
- `make demo` runs `demo_reset` which **wipes `data/inbox.json` and
  `data/extracted_capabilities.json`**. Do NOT run it while a live harvest is
  mid-flight — it destroys un-correlated work (this happened 2026-06-12).
- Never auto-publish mined cases into `data/cases.json`; candidates go to
  `data/case_candidates.json` for human review.

## Current State (2026-06-12 evening)

- 202 arXiv papers ingested 2026-06-12. Run 1 extracted 26, run 2 reached 56/202
  (50 kept) then hit Pro/Max session limit. Before correlate ran, `make demo` at
  15:08 wiped inbox (146 pending) + extracted caps (50). **That harvest is lost.**
  All 202 ids remain in `data/seen_ids.json`, so re-ingest skips them; recovery =
  remove arXiv ids from seen_ids and rerun `make live` (full reprocess).
- `data/` currently reflects demo-fixture state plus earlier correlated signals
  (30 signals; case scores boosted: nn 100, ev 97, sail 87, geo 80, …).
- Repo has trust & explainability slice committed (signal schema v1, provenance UI,
  Makefile `demo-reset` / `live-small`).

## Pending Tasks

**Master plan: `docs/superpowers/plans/2026-06-12-threadline-completion.md`** —
self-contained, ordered tasks with verification commands; work it top to bottom.

Done already (don't redo): `pipeline/ingest_cases.py` (discover → Haiku gate →
Sonnet extract → validate/dedupe → `data/case_candidates.json`),
`pipeline/review_cases.py` (accept/edit/reject TUI), `make cases` / `make
review`, `--cases` flag on `pipeline.run`, round-robin category sampling.

**arXiv harvest recovery (Phase B) is now USER-APPROVED and has its own
runbook: `docs/superpowers/plans/2026-06-12-arxiv-recovery-runbook.md`.**
Any agent may execute it start to finish (batched, resumable).

Remaining (detail in the plan): A1 more seed categories · A2 Haiku dedupe
tiebreak · A3 tests · A4 review edit-validation · B per recovery runbook
above · C source_url link in case detail UI · D `make week` + README ·
E QA checklist. Human task: run `make review` to accept/reject mined
candidates.

## Session Log

- 2026-06-12 (Claude Code): CLI backend (`llm.py`), crash-safe extract resume,
  judge via llm.py in correlate. Two live runs, both hit session limits (26 then
  50 caps extracted). Designed ingest_cases.py (approved, unbuilt).
- 2026-06-12 (Cursor): trust & explainability slice — signal object schema v1 +
  builder + tests, schema_version in site payload, provenance/taxonomy/score UI,
  Makefile demo-reset / live-small. Ran `make demo` (caused the wipe noted above).
- 2026-06-12 (Claude Code): wrote this handoff doc.
- 2026-06-12 (Claude Code): built ingest_cases/review_cases (2 candidates mined),
  completion plan, and arXiv-recovery runbook (user-approved, ready to execute).
