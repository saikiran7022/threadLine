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

Values are `provider:model` — or a comma-separated failover chain, e.g.
`claude:claude-sonnet-4-6,openai:gpt-4o`.

Supported providers: `claude` (`ANTHROPIC_API_KEY` → SDK, else `claude -p` CLI),
`openai` (`OPENAI_API_KEY`, optional `OPENAI_BASE_URL` for OpenRouter/local),
`gemini` (`GOOGLE_API_KEY`), `ollama` (no key, `OLLAMA_HOST` default `localhost:11434`).

Persistent config alternative: `pipeline/llm_config.json` (copy from `.example.json`,
gitignored). Precedence: env var > `llm_config.json` > baked-in defaults above.

## Editing content

- Cases: `data/cases.json`  
- Taxonomy: `taxonomy.json`  
- Signals / scores: produced by pipeline; hand-edit only if you know the schema.

## Pitfalls

- **`--dry-run` extract** restores `data/inbox.json` from a snapshot so the harvest queue is not cleared.  
- **Live extract** removes gated-out papers from the inbox on purpose (saves repeat API cost).  
- **`seen_ids.json`**: ingest skips ids already seen; trim it to re-pull overlapping arXiv items.
