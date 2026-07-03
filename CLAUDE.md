# ThreadLine — agent notes

> **Multi-agent repo.** Read `HANDOFF.md` at session start; update its Current
> State / Pending Tasks / Session Log and commit before ending a work session.

## What this repo is

Python pipeline + single static `site/index.html` that maps **stalled “cases”** to **new paper capabilities** via shared `taxonomy.json` blocker classes. Canonical data lives in flat JSON under `data/`; an optional SQLite + FastAPI layer (`pipeline/migrate.py`, `api/main.py`) can serve the same data over HTTP for larger datasets or non-static deployments — see "Optional SQLite + FastAPI API" below.

## Commands

| Goal | Command |
|------|---------|
| **Fully automated (no human)** | `make auto` or `python -m pipeline.run --auto --judge` — note: `--auto` always runs the judge stage internally; `--judge` has no additional effect here and only matters without `--auto` |
| **Auto + external APIs** | `make auto-full` or `python -m pipeline.run --auto --judge --case-sources` — **currently crashes with `NotImplementedError`** (external-API case ingestion was never implemented; see "Key flags" caveat below) |
| Offline demo | `make demo` or `python -m pipeline.run --dry-run` |
| Rebuild JS only | `make site` or `python -m pipeline.build_site` |
| Live + judge | `make live` or `python -m pipeline.run --judge` |
| Chunked extract | `python -m pipeline.run --extract-limit 25` |
| Filter low-confidence caps | `python -m pipeline.run --min-confidence 0.5` |
| Skip ingest, re-run extract/correlate | `python -m pipeline.run --no-ingest` |
| Filter ingest sources | `python -m pipeline.run --source arxiv,semantic_scholar` — note: `--source` only *filters* sources already `enabled: true` in the resolved sources config; it cannot enable a disabled source. Only `arxiv` is enabled by default (see `pipeline/sources_config.example.json`) — to use `semantic_scholar`/`github_archived`/`rss` for the first time, `cp pipeline/sources_config.example.json data/sources_config.json` and flip the desired source(s) to `enabled: true`, or pass a custom file via `--sources-config` |
| Custom sources config | `python -m pipeline.run --sources-config PATH` |
| Mine cases from seed data | `python -m pipeline.run --cases-github --no-ingest` |
| Derive revival status (offline, safe) | `make status` (`pipeline.derive_status` + `build_site`) |
| Golden-set matcher precision/recall | `make eval` (`pipeline.eval_matcher`, offline, no LLM by default) |
| Run test suite | `make test` or `python3 -m pytest -q` |

`make help` lists the full Makefile target set, including `demo-reset`,
`ingest`, `cases-mine`, `cases-github`, `cases-seeds`, `cases-sources`
(**currently crashes** — `python3 -m pipeline.ingest_cases --case-sources`
exits with `unrecognized arguments: --case-sources`; the flag was never added
to that module's argparser), `sources`, and `rejudge` — see README.md's
"Make targets" table for the quick-reference version.

**`build_site.py` output is split (`schema_version` 2+).** `site/data.js`
carries only a slim per-case payload (the fields the initial page load needs:
cards, search, the globe, ledger/movers). The heavy narrative fields (`then`
/ `blocker` / `unlock` / `now` / `diff` / `impact` / `source_url` /
`source_page`) go into N generated chunk files, `site/data-detail-0.js` ..
`site/data-detail-<N-1>.js`, each populating `window.THREADLINE_DETAILS`;
`index.html` injects the right chunk as a `<script>` tag only when a case's
drawer opens (a `file://` page can't `fetch()`/XHR due to CORS, so a
`<script>` tag is the only lazy-load path that still works fully offline).
This keeps the mandatory initial payload roughly an order of magnitude
smaller while `site/` stays a single static, `file://`-openable page.
`python -m pipeline.build_site` / `make site` regenerates both `data.js` and
the chunk files; because the chunk count can shrink or grow between builds,
`.github/workflows/deploy.yml` runs `rm -f site/data-detail-*.js` to clean
stale chunks before every rebuild — do the same locally if you hand-inspect
`site/` after changing case counts.

## Automated pipeline (`--auto`)

`python -m pipeline.run --auto` runs every stage end-to-end with no human steps:

1. **Case mining** — Wikipedia BFS (`ingest_cases.run`) + all curated seed files
2. **Auto-accept** — `pipeline/auto_accept.py` promotes validated candidates with  
   `confidence ≥ THRESHOLD` (default **0.65**) straight to `data/cases.json`.  
   Below-threshold candidates stay in `data/case_candidates.json` for optional manual review.
3. **Paper ingest** — arXiv + configured sources
4. **Extract** — Haiku gate + Sonnet JSON capability extraction
5. **Correlate + judge** — taxonomy blocker∩capability matching + LLM judge scoring
   (semantic recall is **not** part of this default path — see
   "Semantic recall (embeddings, opt-in)" below)
5.5. **Derive status** — `pipeline/derive_status.py` refreshes each case's
   revival score/status (same offline, deterministic logic as `make status`)
   before the site rebuild
6. **Rebuild site** — `site/data.js` updated

Key flags:
| Flag | Default | Purpose |
|---|---|---|
| `--auto-threshold F` | `0.65` | Min confidence for auto-acceptance |
| `--accept-all` | off | Accept every validated candidate (ignore confidence) |
| `--case-sources` | off | Also pull from ClinicalTrials/SBIR/Patents APIs — **not implemented: currently crashes with `NotImplementedError`** (`pipeline.ingest_cases.run_from_case_sources` does not exist) |

Auto-accept can also run standalone:
```bash
python -m pipeline.auto_accept                  # default threshold 0.65
python -m pipeline.auto_accept --threshold 0.70
python -m pipeline.auto_accept --accept-all      # accept all valid candidates
```

## Other `pipeline.run` flags

General flags outside `--auto`, mostly for tuning cost/latency/scope of a run:

| Flag | Env var | Default | Purpose |
|---|---|---|---|
| `--min-confidence F` | — | `0.0` | Skip extracted capabilities below confidence `F` (0.0-1.0) |
| `--source SRC,...` | — | all enabled | Comma-separated ingest source names to filter to. **Filters only — does not enable.** A source must already have `enabled: true` in the resolved sources config (`data/sources_config.json`, or `pipeline/sources_config.example.json` if that file is absent) or it is skipped regardless of `--source`. Out of the box only `arxiv` is enabled; `semantic_scholar`, `github_archived`, and `rss` are `enabled: false`. To use one for the first time: `cp pipeline/sources_config.example.json data/sources_config.json` and flip it to `enabled: true` (or use `--sources-config` with a custom file). `python -m pipeline.ingest --list-sources` shows current enabled/disabled state |
| `--sources-config PATH` | — | `data/sources_config.json` (or example) | Custom sources config JSON |
| `--no-ingest` | — | off | Skip the ingest stage (re-run extract/correlate only) |
| `--cases-github` | — | off | Mine cases from `seed_cancelled_programs.json` instead of Wikipedia |
| `--seed-workers N` | `THREADLINE_SEED_WORKERS` | `4` | With `--cases-github`: parallel curated-seed LLM extract workers |
| `--extract-workers N` | `THREADLINE_EXTRACT_WORKERS` | `5` | Parallel gate/extract LLM workers |
| `--judge-workers N` | `THREADLINE_JUDGE_WORKERS` | `5` | With `--judge`: parallel judge LLM workers |

```bash
python -m pipeline.run --extract-workers 8         # parallel extract (default 5)
python -m pipeline.run --judge --judge-workers 8   # parallel judge (default 5)
python -m pipeline.run --cases-github --no-ingest --seed-workers 4
```

## Semantic recall (embeddings, opt-in)

`pipeline/embeddings.py` implements a stdlib-only text-embedding provider
(disk-cached at `data/embeddings_cache.json`) that `pipeline/correlate.py` and
`pipeline/eval_matcher.py` can use to recall case↔capability matches beyond
plain taxonomy blocker∩capability intersection. **This path is opt-in and is
not reached by `make auto`, `make live`, `pipeline.run --judge`, or any other
Makefile target** — `run.py` always calls `correlate.run(use_judge=...)`
without `use_semantic=True`, and its argparser has no `--semantic` flag to
thread through. Run it explicitly via the module CLI:

```bash
python -m pipeline.correlate --semantic          # taxonomy + semantic recall, heuristic accept
python -m pipeline.correlate --semantic --judge  # + LLM judge re-scoring
python -m pipeline.eval_matcher --semantic       # score matcher recall/precision incl. semantic path
```

If the embedding provider is unreachable (ollama down, no key, etc.),
`--semantic` degrades to taxonomy-only matching with a single warning — it
never crashes the run.

| Variable | Default | Purpose |
|---|---|---|
| `THREADLINE_EMBED` | `ollama:nomic-embed-text` | Embedding provider chain, `provider:model` (`ollama` — local, no key, `POST {OLLAMA_HOST}/api/embeddings`; `openai` — batched `POST https://api.openai.com/v1/embeddings` or `OPENAI_BASE_URL`, needs `OPENAI_API_KEY`, model default `text-embedding-3-small`) |
| `THREADLINE_SEMANTIC_TAU` | `0.45` | Cosine-similarity threshold for a semantic match in `correlate.py`; tuned against `scripts/sweep_thresholds.py`'s golden eval set (0.45 tau + 0.40 judge threshold measured **P=1.00 R=0.94 F1=0.97**, vs. taxonomy-only baseline P=1.00 R=0.50) |
| `THREADLINE_TOPN_PER_CASE` | `3` | Per-case cap on emitted signals after dedupe (clamped to ≥ 1) |

## LLM backends (`pipeline/llm.py`)

All LLM calls go through `ask_role(role, ...)` where `role` ∈ `gate` / `extract` / `judge`.
Each role resolves to an ordered failover chain of `provider:model` steps.

**Model / provider override env vars (set in `.env` or shell):**

| Variable | Default | Purpose |
|---|---|---|
| `THREADLINE_GATE` | `claude:claude-haiku-4-5` | Gate role (cheap triage) |
| `THREADLINE_EXTRACT` | `claude:claude-sonnet-4-6` | Extract role (JSON output) |
| `THREADLINE_JUDGE` | `claude:claude-sonnet-4-6` | Judge role (score relevance) |
| `THREADLINE_CODEX_MODEL` | `gpt-5.4` | Global default model for the `codex` provider |
| `THREADLINE_CODEX_GATE_MODEL` | `gpt-5.4-mini` | Codex model for gate role (fast/cheap) |
| `THREADLINE_CODEX_EXTRACT_MODEL` | `gpt-5.4` | Codex model for extract role |
| `THREADLINE_CODEX_JUDGE_MODEL` | `gpt-5.4` | Codex model for judge role |
| `THREADLINE_CURSOR_MODEL` | `composer-2.5-fast` | Default model for the `cursor` provider |

Values are `provider:model` — or a comma-separated failover chain, e.g.
`claude:claude-sonnet-4-6,openai:gpt-4o`.

Supported providers: `claude` (`ANTHROPIC_API_KEY` → SDK, else `claude -p` CLI),
`openai` (`OPENAI_API_KEY`, optional `OPENAI_BASE_URL` for OpenRouter/local),
`gemini` (`GOOGLE_API_KEY`), `ollama` (no key, `OLLAMA_HOST` default `localhost:11434`),
`codex` (Codex CLI — see below; `OPENAI_API_KEY` *optional* if using ChatGPT Plus),
`cursor` (Cursor agent CLI — see below).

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

**Cursor CLI as automatic backup:** If the `cursor` binary is on `PATH` at
runtime (Cursor IDE ≥3.7), the built-in default chain is also extended with a
`cursor:<model>` step — appended after any codex step. Authentication must be
done once via `cursor agent login` or by setting `CURSOR_API_KEY`. With
`cursor` absent, behaviour is unchanged.

**Codex models available with ChatGPT Plus subscription (no API key needed):**

| Codex model | Speed | Use for |
|---|---|---|
| `gpt-5.5` | Slowest | Frontier quality — overkill for pipeline |
| `gpt-5.4` | Moderate | Extract + judge — strong everyday model |
| `gpt-5.4-mini` | Fast | Gate triage — fast/cheap binary filter |

Note: `gpt-4o`, `o4-mini`, `o3`, `gpt-4.1`, etc. are **not supported** with ChatGPT Plus auth — they require an `OPENAI_API_KEY`.

**Explicit override example** (Claude → Codex CLI fallback):
```bash
export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,codex:gpt-5.4"
export THREADLINE_CODEX_EXTRACT_MODEL="gpt-5.4"   # per-role override
```

**Required PATH:** `codex` (https://github.com/openai/codex). `OPENAI_API_KEY` is
optional — Codex CLI can authenticate via **ChatGPT Plus subscription login**
instead of an API key. If neither is set, auth errors surface on the first exec call.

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
`scripts/threadline_codex_env.sh`. `OPENAI_API_KEY` is optional if you are
authenticated via ChatGPT Plus subscription (`codex` handles auth internally).

## When Anthropic is rate-limited AND you have no OPENAI_API_KEY — Codex Plus

Use the dedicated ChatGPT Plus script (no API key required):

```bash
# Source the script — uses codex CLI with ChatGPT Plus subscription auth
source scripts/threadline_codex_plus_env.sh

# Run as usual
python -m pipeline.run --judge --extract-limit 25
```

The script sets:
- `THREADLINE_GATE=codex:gpt-5.4-mini`   (fast cheap triage)
- `THREADLINE_EXTRACT=codex:gpt-5.4`
- `THREADLINE_JUDGE=codex:gpt-5.4`

## When Anthropic + OpenAI are both unavailable — Cursor CLI backup

Cursor CLI (`cursor agent --print`) is a zero-extra-key backup if you have
Cursor IDE ≥3.7 installed and authenticated:

```bash
# 1. Authenticate once (opens browser)
cursor agent login

# 2. Verify auth
cursor agent status

# 3. Source the Cursor env script — sets all three roles to Cursor CLI
source scripts/threadline_cursor_env.sh

# 4. Run as usual
python -m pipeline.run --judge --extract-limit 25
```

The script's active block ("PATH A: Research-quality Cursor config") sets:
- `THREADLINE_GATE=cursor:gpt-5.4-mini-medium`
- `THREADLINE_EXTRACT=cursor:claude-4.6-sonnet-medium-thinking`
- `THREADLINE_JUDGE=cursor:claude-opus-4-8-thinking-high`

(`composer-2.5-fast` / `composer-2.5` only appear in the commented-out
alternate PATH C block inside the script — check the ACTIVE block in
`scripts/threadline_cursor_env.sh` if this drifts, since other paths can be
uncommented instead.)

**Automatic fallback (no script needed):** If `cursor` is on PATH and you
just want it as a last-resort backup behind Claude (and Codex), do nothing —
`_default_chain()` appends `cursor:<THREADLINE_CURSOR_MODEL>` automatically.

| Variable | Default | Purpose |
|---|---|---|
| `THREADLINE_CURSOR_MODEL` | `composer-2.5-fast` | Default model for the `cursor` provider |

Available models: run `cursor agent --list-models` or see
`scripts/threadline_cursor_env.sh` for the confirmed slug list.

## Multiple accounts / provider profiles (`scripts/switch.sh`)

If you hit per-account rate limits and have a second Claude/Cursor account (or
just want a one-command way to flip between providers), use the profile
switcher instead of exporting `THREADLINE_*` vars by hand:

```bash
cp .env.profiles.example .env.profiles   # gitignored — fill in your extra keys
source scripts/switch.sh claude          # first Claude account (default)
source scripts/switch.sh claude2         # second Claude account (ANTHROPIC_API_KEY_2)
source scripts/switch.sh cursor          # Cursor CLI, Claude-tier models
source scripts/switch.sh cursor2         # second Cursor account (CURSOR_API_KEY_2)
source scripts/switch.sh codex           # Codex CLI / ChatGPT Plus
source scripts/switch.sh auto            # Claude → Cursor failover chain
source scripts/switch.sh list            # show all profiles + current chains
source scripts/switch.sh reset           # unset overrides, revert to defaults
```

`make switch` prints the same profile list + currently active chains without
sourcing anything. `.env.profiles` is gitignored — never commit real keys to
`.env.profiles.example`.

### Research-quality Cursor models (recommended)

ThreadLine's value is in the **judge** step — connecting stalled cases to new
paper capabilities is a reasoning task, so the judge role gets the strongest
model. Recommended Cursor config (active PATH A in both Cursor scripts):

| Role | Cursor slug | Why |
|---|---|---|
| `gate` | `gpt-5.4-mini-medium` | fast/cheap binary triage (high recall) |
| `extract` | `claude-4.6-sonnet-medium-thinking` | structured JSON capability extraction with reasoning |
| `judge` | `claude-opus-4-8-thinking-high` | strongest model — connects the dots between cases and capabilities |

```bash
export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"
```

### Using Anthropic-tier Claude models via Cursor CLI

To mirror the repo's Sonnet/Opus tiers through the Cursor backend, source the
dedicated script:

```bash
source scripts/threadline_cursor_claude_models.sh
python -m pipeline.run --judge --extract-limit 25
```

**Slug caveat — Cursor uses its own model IDs, not Anthropic API names.** These
are confirmed against `cursor agent --list-models` on this machine:

| Anthropic API name | Cursor CLI slug | Notes |
|---|---|---|
| `claude-sonnet-4-6` | `claude-4.6-sonnet-medium` / `claude-4.6-sonnet-medium-thinking` | Sonnet 4.6 (use `-thinking` for reasoning) |
| *(top research tier)* | `claude-opus-4-8-thinking-high` | Opus 4.8 Thinking — best for the judge role |
| `claude-haiku-4-5` | *(no equivalent)* | **Cursor CLI `--list-models` exposes no Haiku slug**; use `gpt-5.4-mini-medium` or `composer-2.5-fast` for gate |

The old `sonnet-4.6` slug **DOES NOT EXIST** — `cursor:sonnet-4.6` will fail.
Use `cursor:claude-4.6-sonnet-medium-thinking` instead. Verify current IDs with:

```bash
cursor agent --list-models | grep -iE 'sonnet|opus'
```

**Recommended exports (active in the script's PATH A):**

```bash
export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"                 # fast triage, Haiku substitute
export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking" # Sonnet 4.6 Thinking — extract
export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"       # Opus 4.8 Thinking — judge
```

Or with Claude-first failover (PATH C in the script):

```bash
export THREADLINE_GATE="claude:claude-haiku-4-5,cursor:gpt-5.4-mini-medium"
export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,cursor:claude-4.6-sonnet-medium-thinking"
export THREADLINE_JUDGE="claude:claude-sonnet-4-6,cursor:claude-opus-4-8-thinking-high"
```

## Pre-flight CLI verification

Before a long live run, verify that every CLI provider in your current chains
is on PATH and authenticated:

```bash
# Quick one-off check (prints "ok" per provider or exits with fix instructions)
python -m pipeline.run --verify-llm-clis --dry-run

# Or trigger via env var (useful in wrapper scripts)
THREADLINE_VERIFY_CLIS=1 python -m pipeline.run --judge --extract-limit 25
```

**What it checks** (only for providers that appear in the resolved chains):

| Provider | Check |
|----------|-------|
| `claude` | `ANTHROPIC_API_KEY` present (SDK path) **or** `claude --version` succeeds (CLI path) |
| `codex`  | binary on PATH + `codex --version` succeeds (`OPENAI_API_KEY` optional — ChatGPT Plus subscription auth is accepted) |
| `cursor` | binary on PATH + `cursor agent status` exits 0 (true auth check) |

Pure-SDK/HTTP providers (`openai`, `gemini`, `ollama`) are not checked — their
credentials are validated on the first real API call.

**Default: off.** `--verify-llm-clis` is not enabled by default so CI/dry-run
runs are unaffected. Turn it on manually or via `THREADLINE_VERIFY_CLIS=1`.

## Optional SQLite + FastAPI API

The static `site/index.html` + `site/data.js` path is the default and requires
no server. For larger datasets or a non-static deployment, `data/*.json` can
also be served over HTTP from SQLite:

```bash
make migrate     # python -m pipeline.migrate — one-shot import of data/*.json into data/threadline.db
make api         # uvicorn api.main:app --reload --port 8000
```

`api/main.py` reads `data/threadline.db` and exposes `/health`, `/stats`,
`/taxonomy`, `/fields`, `/cases`, `/cases/{case_id}`, `/signals`, and `/runs`.
`render.yaml` and `Dockerfile`
at the repo root deploy this API server (e.g. to Render.com) as an
alternative or complement to the static-site deploy in "Deploy the static
site" in README.md — the DB is rebuilt from the same `data/*.json` files, so
either path (or both) can be kept in sync from the same pipeline output.

**`make migrate` is not the only thing that touches `data/threadline.db`.**
Ordinary pipeline runs opportunistically sync into SQLite as a best-effort
side effect, on top of writing their usual `data/*.json` output:

- `pipeline/ingest.py` calls `db.init_db()` + `upsert_paper()` for every fresh
  item it just wrote to the inbox.
- `pipeline/correlate.py` calls `db.init_db()` + upserts affected cases and
  new signals after scoring.
- `pipeline/auto_accept.py` calls `db.init_db()` + `upsert_case()` for each
  candidate it just promoted straight into `data/cases.json`.

All three wrap the sync in `try/except`, print `[stage] WARN SQLite sync
failed (non-fatal): ...` on failure, and never raise — a broken or missing
`threadline.db` cannot break a normal run. This happens **even in
`--dry-run`/offline mode**: `python -m pipeline.run --dry-run` still calls
`ingest.run()` on whatever fixture candidates it fetched, and that function's
unconditional sync block runs against them same as a live pull. So
`data/threadline.db` can exist and be partially populated purely from
`--dry-run` usage, without `make migrate` ever having been run.

What the incremental syncs **don't** do: touch the `capabilities` table, or
backfill anything the current run didn't just produce. `make migrate`
(`python -m pipeline.migrate`) remains the only one-shot way to (re)populate
the whole DB — including capabilities — from `data/*.json`; run it after
deleting `threadline.db`, or before the first `make api`.

## Editing content

- Cases: `data/cases.json`  
- Taxonomy: `taxonomy.json`  
- Signals / scores: produced by pipeline; hand-edit only if you know the schema.

## Pitfalls

- **`--dry-run` extract** restores `data/inbox.json` from a snapshot so the harvest queue is not cleared.  
- **Live extract** removes gated-out papers from the inbox on purpose (saves repeat API cost).  
- **`seen_ids.json`**: ingest skips ids already seen; trim it to re-pull overlapping arXiv items.
