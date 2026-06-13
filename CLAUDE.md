# ThreadLine — agent notes

> **Multi-agent repo.** Read `HANDOFF.md` at session start; update its Current
> State / Pending Tasks / Session Log and commit before ending a work session.

## What this repo is

Python pipeline + single static `site/index.html` that maps **stalled “cases”** to **new paper capabilities** via shared `taxonomy.json` blocker classes. No database in v0.

## Commands

| Goal | Command |
|------|---------|
| Offline demo | `make demo` or `python -m pipeline.run --dry-run` |
| Rebuild JS only | `make site` or `python -m pipeline.build_site` |
| Live + judge | `make live` or `python -m pipeline.run --judge` |
| Chunked extract | `python -m pipeline.run --extract-limit 25` |

## LLM backends (`pipeline/llm.py`)

All LLM calls go through `ask_role(role, ...)` where `role` ∈ `gate` / `extract` / `judge`.
Each role resolves to an ordered failover chain of `provider:model` steps.

**Model / provider override env vars (set in `.env` or shell):**

| Variable | Default | Purpose |
|---|---|---|
| `THREADLINE_GATE` | `claude:claude-haiku-4-5` | Gate role (cheap triage) |
| `THREADLINE_EXTRACT` | `claude:claude-sonnet-4-6` | Extract role (JSON output) |
| `THREADLINE_JUDGE` | `claude:claude-sonnet-4-6` | Judge role (score relevance) |
| `THREADLINE_CODEX_MODEL` | `gpt-4o` | Default model for the `codex` provider |

Values are `provider:model` — or a comma-separated failover chain, e.g.
`claude:claude-sonnet-4-6,openai:gpt-4o`.

Supported providers: `claude` (`ANTHROPIC_API_KEY` → SDK, else `claude -p` CLI),
`openai` (`OPENAI_API_KEY`, optional `OPENAI_BASE_URL` for OpenRouter/local),
`gemini` (`GOOGLE_API_KEY`), `ollama` (no key, `OLLAMA_HOST` default `localhost:11434`),
`codex` (Codex CLI — see below).

Persistent config alternative: `pipeline/llm_config.json` (copy from `.example.json`,
gitignored). Precedence: env var > `llm_config.json` > baked-in defaults above.

### Failover & Codex CLI

`ask_role()` walks the failover chain left-to-right. Quota/rate-limit errors
(`429`, `session limit`, `overloaded`, etc.) skip retries and advance immediately
to the next step; other errors retry twice (10 s, 20 s backoff) before advancing.

**Codex CLI as automatic backup:** If the `codex` binary is on `PATH` at
runtime, the built-in default chain for every role is extended with a
`codex:<model>` step. This means Claude is always tried first; Codex CLI is
reached only after Claude is exhausted. With `codex` absent, behaviour is
unchanged.

**Explicit override example** (Claude → Codex CLI fallback, custom model):
```bash
export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,codex:gpt-4o"
export THREADLINE_CODEX_MODEL="gpt-4o"   # or any model codex exec supports
```

**Required PATH:** `codex` (https://github.com/openai/codex) and `OPENAI_API_KEY`.

**Output cleanliness:** the provider invokes `codex exec --sandbox read-only
--ask-for-approval never --ephemeral --output-last-message <tmpfile>`, capturing
the agent's final message via a temp file rather than stdout, so TUI progress
lines never reach the JSON parser in `extract.py` / `correlate.py`.

## When Anthropic is rate-limited

Claude session limits or quota exhaustion? Switch all three role chains to
OpenAI (or Codex CLI) without touching any code:

```bash
# 1. Set your OpenAI key (if not already in the environment)
export OPENAI_API_KEY="sk-..."

# 2. Source the switch script — overrides GATE / EXTRACT / JUDGE for this shell
source scripts/threadline_codex_env.sh

# 3. Run as usual
python -m pipeline.run --judge --extract-limit 25
```

The script sets:
- `THREADLINE_GATE=openai:gpt-4o-mini`  (cheap triage)
- `THREADLINE_EXTRACT=openai:gpt-4o`
- `THREADLINE_JUDGE=openai:gpt-4o`

To re-enable Claude: `unset THREADLINE_GATE THREADLINE_EXTRACT THREADLINE_JUDGE`
(or start a fresh shell — env vars are not persisted to disk by the script).

Codex CLI path (if `codex` binary is on PATH): uncomment PATH B inside
`scripts/threadline_codex_env.sh`. Requires `OPENAI_API_KEY` regardless.

## Editing content

- Cases: `data/cases.json`  
- Taxonomy: `taxonomy.json`  
- Signals / scores: produced by pipeline; hand-edit only if you know the schema.

## Pitfalls

- **`--dry-run` extract** restores `data/inbox.json` from a snapshot so the harvest queue is not cleared.  
- **Live extract** removes gated-out papers from the inbox on purpose (saves repeat API cost).  
- **`seen_ids.json`**: ingest skips ids already seen; trim it to re-pull overlapping arXiv items.
