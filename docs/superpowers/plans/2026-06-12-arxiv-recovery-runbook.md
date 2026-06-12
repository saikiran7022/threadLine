# Runbook: Recover and Ingest the 202-Paper arXiv Harvest

**Audience:** any coding agent (Cursor, Codex, etc.). Self-contained — no other
context needed beyond this file. Written for batch execution: the run WILL be
interrupted by LLM session limits; that is normal and progress is never lost.

**The user has already authorized this recovery.** No further permission needed
to trim the ledger or burn LLM quota on these 202 papers.

## Background (read once)

On 2026-06-12, 202 arXiv papers were ingested into `data/inbox.json`. Extraction
reached 56 papers (50 capabilities kept), then an accidental `make demo` wiped
both `data/inbox.json` and `data/extracted_capabilities.json` before correlation
ran. All 202 paper ids still sit in `data/seen_ids.json`, which makes
`pipeline/ingest_arxiv.py` skip them as "already seen". Recovery = remove the
arXiv ids from that ledger (keeping the 5 fixture `fix.*` ids), then rerun the
live pipeline in small batches until the inbox is empty.

## Hard rules (do not violate)

1. **NEVER run `make demo`, `make demo-reset`, or `python3 -m pipeline.demo_reset`
   during this runbook.** They wipe `data/inbox.json` and
   `data/extracted_capabilities.json` — exactly the disaster being recovered from.
2. All LLM calls already go through `pipeline/llm.py` (`ANTHROPIC_API_KEY` SDK if
   set, else `claude -p` CLI). Do not modify model strings: gate =
   `claude-haiku-4-5`, extract/judge = `claude-sonnet-4-6`.
3. Do not edit `data/seen_ids.json` by hand beyond what Step 1's script does.
4. Do not "clean up" or rewrite `data/*.json` files between batches. The pipeline
   is crash-safe by design: it flushes after every paper, and a failed/aborted
   paper stays at the queue front for the next run.
5. Commit after Step 3 (script) and after the final batch (data), nothing in
   between unless a session is ending mid-recovery (then commit data as a
   checkpoint, see Step 6).

## Step 1 — Create the recovery script

Create `pipeline/recover_seen.py` with exactly this content:

```python
"""Remove arXiv ids from seen_ids.json so the next live run re-pulls them.

Fixture ids (fix.*) are kept. Run ONLY when intentionally reprocessing —
every removed id will be re-fetched, re-gated, and re-extracted (LLM cost).
"""
import json
from pathlib import Path

SEEN = Path(__file__).resolve().parent.parent / "data" / "seen_ids.json"


def run() -> None:
    ids = json.loads(SEEN.read_text())
    keep = sorted(i for i in ids if i.startswith("fix."))
    removed = len(ids) - len(keep)
    SEEN.write_text(json.dumps(keep, indent=2) + "\n")
    print(f"[recover] removed {removed} arXiv ids, kept {len(keep)} fixture ids")


if __name__ == "__main__":
    run()
```

## Step 2 — Verify preconditions, then run it

```bash
# Expect: 207 ids before, only fixture items (ids starting "fix.") in inbox
python3 -c "import json; print(len(json.load(open('data/seen_ids.json'))))"
python3 -c "import json; print([p['id'] for p in json.load(open('data/inbox.json'))])"

python3 -m pipeline.recover_seen
# Expect output: [recover] removed 202 arXiv ids, kept 5 fixture ids
```

If the "before" count is not 207 or the inbox contains non-`fix.*` ids, STOP and
report to the user — state has drifted since this runbook was written.

## Step 3 — Commit the script

```bash
git add pipeline/recover_seen.py
git commit -m "feat: recover_seen script to re-queue wiped arXiv harvest"
```

(Do NOT commit `data/seen_ids.json` yet — it gets committed with the final data.)

## Step 4 — Batch ingestion loop

Run this command repeatedly until done:

```bash
python3 -u -m pipeline.run --judge --extract-limit 25
```

Each pass: re-ingests any un-seen papers into the inbox (first pass pulls the
202), extracts at most 25 of them (Haiku gate → Sonnet JSON), correlates with
the Sonnet judge, rebuilds `site/data.js`. Expect roughly 8–9 passes.

Between passes, check progress:

```bash
python3 -c "import json; print('inbox left:', len(json.load(open('data/inbox.json'))))"
```

**Done when `inbox left: 0`** (fixture items may remain if they were never
seeded — anything `fix.*` left over is fine to ignore; the real target is zero
arXiv papers pending).

### Handling interruptions (expected, not errors)

- **Session limit**: output contains something like
  `You've hit your session limit · resets 3pm (America/Chicago)`. The run exits
  nonzero with the current paper left at the queue front. Wait until the stated
  reset time, then rerun the same command. Nothing is lost.
- **Any other crash / Ctrl-C / network error**: just rerun the same command.
  Every paper's result is flushed to disk before the next one starts.
- **Do not** delete or reset any `data/*.json` file to "fix" an error. If a pass
  fails repeatedly on the same paper, capture the exact error output and report
  to the user instead.

## Step 5 — Final verification

```bash
python3 -c "
import json
print('inbox:', len(json.load(open('data/inbox.json'))))
print('extracted (pending correlate):', len(json.load(open('data/extracted_capabilities.json'))))
print('signals:', len(json.load(open('data/signals.json'))))
"
head -c 60 site/data.js   # must start with: window.THREADLINE_DATA = {
```

Expect: inbox 0, extracted 0 (correlate consumes them), signals well above the
pre-recovery count (~30). Open `site/index.html` — case scores updated, signal
list populated, no console errors.

## Step 6 — Commit data + update handoff

```bash
git add data/ site/data.js
git commit -m "data: recovered 202-paper arXiv harvest, correlated and published"
```

Then update `HANDOFF.md`:
- **Current State**: harvest recovered, N capabilities extracted, M signals,
  inbox empty.
- **Session Log**: append one line (agent name, date, what ran).
- Commit: `docs: handoff update after arXiv harvest recovery`.

If a session ends mid-recovery (e.g., out of credits), still do this step:
commit `data/` as-is with message
`data: arXiv recovery checkpoint, N papers remaining` and note the remaining
count in HANDOFF.md so the next agent (any tool) resumes with Step 4.
