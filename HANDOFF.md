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
- `make demo` runs `demo_reset` which **wipes `data/inbox.json` and
  `data/extracted_capabilities.json`**. Do NOT run it while a live harvest is
  mid-flight — it destroys un-correlated work (this happened 2026-06-12).
- Never auto-publish mined cases into `data/cases.json`; candidates go to
  `data/case_candidates.json` for human review.

## Current State (2026-06-12 evening — mid-recovery checkpoint)

- arXiv recovery runbook executing. `pipeline/recover_seen.py` written and
  committed. `data/seen_ids.json` trimmed to 5 fixture ids (202 arXiv ids removed).
- Batch 1 ran: re-ingested 202 papers (inbox now 207 total), extracted 25
  capabilities (all kept in `data/extracted_capabilities.json`), then correlate/judge
  hit **Claude CLI session limit** (resets 10:40pm America/Chicago). Inbox: **182
  arXiv papers remaining**.
- **Next agent**: re-run `python3 -u -m pipeline.run --judge --extract-limit 25`
  after 10:40pm CT. Repeat until inbox = 0. Nothing else needed before that.
- `data/` checkpointed: extracted_capabilities.json has 25 pending items,
  signals.json unchanged from pre-recovery (30 signals), site/data.js not yet rebuilt.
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
