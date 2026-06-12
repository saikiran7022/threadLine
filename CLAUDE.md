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

1. `ANTHROPIC_API_KEY` in environment or `.env` → Anthropic SDK  
2. Else `claude` on `PATH` → `claude -p --model …` (subscription)  
3. Else live mode exits; use `--dry-run`

## Editing content

- Cases: `data/cases.json`  
- Taxonomy: `taxonomy.json`  
- Signals / scores: produced by pipeline; hand-edit only if you know the schema.

## Pitfalls

- **`--dry-run` extract** restores `data/inbox.json` from a snapshot so the harvest queue is not cleared.  
- **Live extract** removes gated-out papers from the inbox on purpose (saves repeat API cost).  
- **`seen_ids.json`**: ingest skips ids already seen; trim it to re-pull overlapping arXiv items.
