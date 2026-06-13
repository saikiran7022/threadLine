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

## Current State (2026-06-13 — judge scores backfilled + rejudge script added)

- **Inbox drained to 0.** All 69 arXiv papers processed across 3 batches.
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

Deploy follow-up (human): confirm latest "Deploy to GitHub Pages" workflow run
is green and that Settings → Pages still points to "GitHub Actions".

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
