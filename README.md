# ThreadLine

Find another field that has faced your constraint, see what actually worked
there, and design a test before borrowing the idea.

**Try it locally** with Python 3.11+:

```bash
make serve
# or: python3 -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open [the problem board](http://127.0.0.1:8080/). The committed site works
without a build, network access, model key or account. Only following evidence
links takes you to outside sites. The local workspace belongs to this browser
and origin, not a server. Export important results before clearing site data.

## Try three questions

- **“Who said what in my meeting?”** Speaker attribution borrows a constraint
  from tracking vehicles across cameras. Read the limits on overlapping voices,
  inspect the sources, and use the proposed test to compare wrong and missing
  labels. Nothing here claims to have solved a 12-person recording.
- **“My transcript includes words when nobody is talking.”** This is a
  different problem: try two thresholds, as in a noisy electrical switch.
- **“My drone batteries are too heavy.”** Go beyond the seven authored
  briefs: see energy-per-mass precedents from other industries. Compare
  watt-hours at the same total mass and load before inferring a benefit.

Use **Add problem** to keep a private draft, or save an existing brief and
record test notes. **Research archive** lets you inspect underlying cases,
filter by problem → contributing field, and follow one paper to all its
case associations. Share `#problem=speaker-labels`, `#case=wave` or
`#paper=2606.11140`; local notes and draft contents aren't in the URL.

## How to read a connection

- Briefs are hand-authored in `site/data/problem-briefs.json`. Each separates
  reported evidence from an analogy, its limitations and an unrun experiment.
  A discussion post documents a problem, not independent verification.
- The browser ranks titles and keywords with domain/intent rules, not an LLM.
  Eight archive rules require a bottleneck **and** a constraint, then a
  cross-field case with a corresponding mechanism in its unlock text.
  Rules are deliberately narrow; no match is not proof that no solution exists.
- Archive records include generated summaries. Status and scores can be
  inferred, not measurements of success. The checked-in 11,004 raw cases
  yield 10,987 distinct titles after grouping formatting variants and
  acronyms that repeat the preceding words’ initials. Filters apply first:
  Computing & AI → Manufacturing shows 1,838 cases from 1,841 records
  (981 from 982 when stalled). Open **Other records grouped under this title**
  to inspect the originals and their sources. Existing case links still work.
- The 104 raw signals include 8 fixtures and 19 unsourced seed notes. Neither
  counts as evidence. The other 77 extractions group into 75 case–paper pairs
  across 47 papers. Multiple extractions of one paper are not independent
  validation. No time-window or live popularity claims are made.

---

## Pipeline overview

```mermaid
flowchart LR
    subgraph PAST["⏮  Past — stalled projects"]
        W["Wikipedia\nabandoned-tech corpus"]
        IC["ingest_cases.py\nHaiku gate · Sonnet extract"]
        CC[("case_candidates.json")]
        RV["make review\nhuman TUI"]
        CA[("cases.json")]
    end

    subgraph PRESENT["⏭  Present — new research"]
        AX["arXiv\nnew papers"]
        IA["ingest_arxiv.py\nno key needed"]
        IB[("inbox.json")]
        EX["extract.py\nHaiku gate · Sonnet JSON"]
        EC[("capabilities")]
    end

    TX{{"taxonomy.json\nblocker / capability\nvocabulary"}}

    CO["correlate.py\nblocker ∩ capability\n+ optional Sonnet judge"]
    SIG[("signals.json")]
    BS["build_site.py"]
    UI["🌐  site/index.html"]

    W --> IC --> CC --> RV --> CA --> TX
    AX --> IA --> IB --> EX --> EC --> TX
    TX --> CO --> SIG --> BS --> UI
```

**LLM tier routing keeps costs sane:** every abstract hits the cheap gate
(Haiku); only papers that pass reach Sonnet for structured extraction;
judging only runs on actual taxonomy matches.

---

## Repository layout

```
threadline/
├── site/                   # static frontend (deploy anywhere)
│   ├── index.html          # static shell; presentation in style.css
│   ├── app.js, catalog.js  # views, workspace, local search and source grouping
│   ├── data/               # authored problem briefs
│   └── data*.js            # generated highlights + on-demand full archive
├── data/                   # canonical JSON (cases, signals, capabilities)
├── pipeline/
│   ├── ingest.py           # harvest papers from enabled source plugins
│   ├── extract.py          # Haiku gate → Sonnet structured extraction, crash-safe resume
│   ├── correlate.py        # blocker ∩ capability matching, signals, revival scores
│   ├── ingest_cases.py     # past side: mine stalled cases from Wikipedia (LLM)
│   ├── review_cases.py     # past side: human accept / edit / reject TUI
│   ├── llm.py              # per-role failover chains (claude/openai/gemini/ollama/codex/cursor)
│   ├── build_site.py       # publish data/*.json → site/data.js
│   └── run.py              # orchestrator
└── taxonomy.json           # shared blocker / capability vocabulary (the correlation key)
```

---

## Development and verification

```bash
make site                         # after editing briefs or data/*.json
python3 -m pip install pytest
make test                         # Python and Node.js 18+; no credentials
python3 -m pip install playwright
python3 -m playwright install chromium   # skip if google-chrome is on PATH
python3 tests/browser.py          # with make serve running separately
```

Optional SQLite/API mode: `make install`, `make migrate`, then `make api`
(port 8000). Set `window.THREADLINE_API_BASE = "http://127.0.0.1:8000"` in
an inline script before `app.js` to use the paginated API. The client keeps
the static archive if loading fails. Re-run migration after JSON changes.
`THREADLINE_TEST_API=http://127.0.0.1:8000 python3 tests/browser.py` checks
the live local API alongside the static flow. In API mode the server supplies
cases and signals only; it never receives your query or workspace.

> **Working on this repo (human or AI agent)?** Read `HANDOFF.md` first, then
> `CLAUDE.md` for the full LLM-backend and command reference. Update `HANDOFF.md`
> before ending a session.

---

## Live mode

```bash
pip install -r requirements.txt

# Set your Anthropic key (or rely on the Claude CLI — see CLAUDE.md)
cp .env.example .env   # add ANTHROPIC_API_KEY

python -m pipeline.run                      # arXiv ingest + LLM extraction
python -m pipeline.run --judge              # + Sonnet relevance judging per match ✓ recommended
python -m pipeline.run --extract-limit 25  # process 25 papers this run; rerun to drain
```

Extract is **crash-safe**: progress is flushed to disk after every paper; rerun
the same command to resume from exactly where you left off.

---

## Environment variables (quick reference)

ThreadLine resolves model backends per role (`gate` / `extract` / `judge`).
Use `.env` (copy from `.env.example`) or shell exports.

| Variable | Default | Purpose |
|---|---|---|
| `THREADLINE_GATE` | `claude:claude-haiku-4-5` | Gate role chain |
| `THREADLINE_EXTRACT` | `claude:claude-sonnet-4-6` | Extract role chain |
| `THREADLINE_JUDGE` | `claude:claude-sonnet-4-6` | Judge role chain |
| `THREADLINE_VERIFY_CLIS` | unset | Set `1` to verify CLI providers before run |
| `ANTHROPIC_API_KEY` | unset | Anthropic SDK auth (if not using `claude` CLI) |
| `OPENAI_API_KEY` | unset | OpenAI provider auth (optional for Codex Plus flow) |
| `GOOGLE_API_KEY` | unset | Gemini provider auth |
| `OLLAMA_HOST` | `localhost:11434` | Ollama endpoint |
| `CURSOR_API_KEY` | unset | Optional Cursor CLI auth (alternative to login) |

Examples:

```bash
# Claude-first with Codex fallback for extraction
export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,codex:gpt-5.4"

# Verify any CLI providers in your active chains before a long run
THREADLINE_VERIFY_CLIS=1 python -m pipeline.run --judge --extract-limit 25
```

For complete failover + model guidance, see `CLAUDE.md`.

---

## Mining new cases (the past side)

Hand-curated cases live in `data/cases.json`. To scale that catalog:

```bash
make cases     # crawl Wikipedia abandoned-tech categories → data/case_candidates.json
               # (Haiku gate + Sonnet extract; never auto-published)

make review    # interactive TUI: accept / edit / reject each candidate
               # accepted entries are promoted into data/cases.json and site rebuilt
```

Mined candidates carry a `source_url` that renders as a source link in the case
drawer on the live site.

---

## Weekly cadence

```bash
make week      # small judged arXiv pass (25 papers) + case-mining pass (15 Wikipedia pages)
# then:
make review    # triage any newly mined case candidates
```

`make week` runs `python -m pipeline.run --judge --extract-limit 25` followed by
`python -m pipeline.ingest_cases --max-pages 15`. Quota-friendly small batches —
safe to run on a cron or manually each week.

---

## Make targets

| Command | What it does |
|---------|-------------|
| `make install` | `pip install -r requirements.txt` |
| `make demo` or `make serve` | Serve the committed site locally, without resetting data |
| `make site` | Rebuild both site bundles, no LLM |
| `make live` | Full judged pipeline (needs network + LLM backend) |
| `make live-small` | Live pipeline, extract at most 25 papers + judge |
| `make cases` | Mine stalled-case candidates from Wikipedia (LLM) |
| `make review` | Interactive review TUI for mined candidates |
| `make week` | Weekly refresh: small arXiv pass + judge, then case mining |

> **Avoid `make demo-reset` and direct `pipeline.run --dry-run` in a working
> checkout.** The former wipes both queues; the latter can still rewrite live
> case scores and signals. Neither is needed to preview the board.

---

## LLM backends

All LLM calls route through `pipeline/llm.py` using per-role failover chains.
Each role (`gate` / `extract` / `judge`) resolves an ordered list of
`provider:model` steps; quota/rate-limit errors advance immediately to the next
step.

**Supported providers:** `claude` (Anthropic SDK or `claude -p` CLI), `openai`,
`gemini`, `ollama`, `codex` (Codex CLI — ChatGPT Plus, no API key needed),
`cursor` (Cursor CLI ≥ 3.7).

**Default models:**

| Role | Default | Notes |
|------|---------|-------|
| `gate` | `claude-haiku-4-5` | cheap binary filter |
| `extract` | `claude-sonnet-4-6` | structured JSON extraction |
| `judge` | `claude-sonnet-4-6` | relevance scoring per match |

Override via env vars or `pipeline/llm_config.json`:

```bash
export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,codex:gpt-5.4"
```

**When Claude is rate-limited** — switch to Codex CLI (ChatGPT Plus, no API key)
or OpenAI in one command:

```bash
source scripts/threadline_codex_plus_env.sh   # ChatGPT Plus, no OPENAI_API_KEY needed
source scripts/threadline_cursor_env.sh        # Cursor CLI fallback (IDE ≥ 3.7)
```

Full model tables, CLI auth steps, and failover chain docs: **[CLAUDE.md](CLAUDE.md)**.

---

## How correlation works

```
stalled case   →  blocker classes   ┐
                                    ├─ intersection → signal
new paper      →  capability classes ┘

delta = round(maturity × relevance)   capped at +5
```

A match = non-empty class intersection. Same-field and cross-field matches both
count; cross-field ones are flagged in the signal headline — they're the
signature insight (e.g. a materials-science paper unblocking a transport project).

---

## How to verify a signal

1. Open **Research archive → Linked papers** and choose a paper.
2. Read the abstract — does it plausibly advance the claimed capability?
3. Inspect the model rationale and linked case — do the labels and mechanism
   align with the case's bottleneck?
4. If a signal looks wrong, edit or remove it in `data/signals.json` and open a
   PR; for systematic fixes, adjust `taxonomy.json` or pipeline prompts

---

## Scope

Physics · energy · materials · aerospace · transport · computing · manufacturing
· earth & resources.

**Bio/medical and cybersecurity are excluded by design** (no `q-bio` / `cs.CR`
categories are polled).

---

## Deploy the static site

### GitHub Pages (default)

1. Push to `main` — the workflow in `.github/workflows/deploy.yml` runs
   `python -m pipeline.build_site` and deploys `site/` automatically.
2. Enable Pages once: **Settings → Pages → Source: GitHub Actions**.
3. Check eligibility for private repositories and the workflow output URL.

Workflow notes:
- Uses `actions/configure-pages`, `actions/upload-pages-artifact`, and
  `actions/deploy-pages` with correct permissions.
- Concurrency is enabled (`cancel-in-progress: true`) so rapid pushes do not
  leave stale deploys queued.
- `site/.nojekyll` is included so Pages serves static paths consistently.

### Other hosts

```bash
# Netlify: connect repo, set publish dir = "site/", no build config needed
# Cloudflare Pages: build command = "python -m pipeline.build_site", output dir = "site/"
# Local preview:
python3 -m http.server --directory site
```

> `site/.nojekyll` is committed — required for GitHub Pages to serve files that
> start with an underscore.

---

## Troubleshooting

- `python -m pipeline.run --dry-run` fails quickly:
  install dependencies with `pip install -r requirements.txt` and verify Python
  3.11+ (`python --version`).
- Live run stalls on LLM quota/rate limits:
  switch providers via `scripts/threadline_codex_plus_env.sh` or
  `scripts/threadline_cursor_env.sh`, then rerun the same command.
- Extraction stopped mid-batch:
  rerun with the same flags; `extract.py` resumes from persisted queue state.
- Site looks stale after data edits:
  run `python -m pipeline.build_site` (or `make site`) to regenerate `site/data.js`.
- GitHub Pages workflow succeeds but site is not visible:
  confirm repo setting **Pages → Source = GitHub Actions** and check latest
  "Deploy to GitHub Pages" run in Actions for environment URL output.

---

## Contributing

1. Read `HANDOFF.md` (current state + pending tasks)
2. Read `CLAUDE.md` (commands, LLM backend reference)
3. Keep `data/case_candidates.json` as the staging area — never write directly to
   `data/cases.json` from automated scripts
4. All LLM calls go through `pipeline/llm.py` `ask_role()` — no direct SDK calls
5. Update `HANDOFF.md` (Current State, Pending Tasks, Session Log) before ending
   any work session

Bug reports and taxonomy improvements are especially welcome — open an issue or
PR describing the mismatch.

---

<div align="center">
<sub>Built by AI agents, supervised by humans. Apache 2.0.</sub>
</div>
