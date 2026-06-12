# ThreadLine Trust & Explainability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace tuple signals with provenance-rich objects end-to-end (correlate → data → UI), then ship a thin ops/UX slice (demo reset, empty states, Makefile, README verify section).

**Architecture:** Extract signal construction into `pipeline/signals.py` (pure functions, unit-tested). `correlate.py` calls it when emitting matches. One-time migration converts `data/signals.json` tuples to seed objects. `build_site.py` adds `meta.schema_version: 1`. `site/index.html` reads objects only and renders source links, taxonomy `<details>`, and score chips. Phase D adds `demo-reset` + Makefile targets without changing the trust schema.

**Tech Stack:** Python 3.12 (stdlib + existing pipeline), pytest for unit tests, static HTML/CSS/JS frontend.

**Spec:** `docs/superpowers/specs/2026-06-12-threadline-trust-design.md`

---

## File map

| File | Responsibility |
|------|----------------|
| `pipeline/signals.py` | Build signal dicts; migrate legacy tuples; taxonomy helpers |
| `tests/test_signals.py` | Unit tests for signal builder + migration |
| `pipeline/correlate.py` | Emit object signals via `signals.build_pipeline_signal` |
| `pipeline/migrate_signals.py` | CLI: convert `data/signals.json` tuples → objects (run once) |
| `pipeline/build_site.py` | Add `meta.schema_version` to payload |
| `pipeline/demo_reset.py` | Strip fixture ids from `seen_ids` so `make demo` re-ingests |
| `data/signals.json` | Migrated object array |
| `site/index.html` | Object-only signal rendering + methodology section |
| `Makefile` | `live-small`, `demo-reset`, update `help` |
| `README.md` | “How to verify a signal” section |

---

## Task 1: Signal builder module + tests

**Files:**
- Create: `pipeline/signals.py`
- Create: `tests/test_signals.py`
- Create: `tests/__init__.py` (empty)

- [ ] **Step 1: Write the failing tests**

Create `tests/__init__.py` (empty file).

Create `tests/test_signals.py`:

```python
from pipeline.signals import (
    build_pipeline_signal,
    migrate_tuple_signal,
    taxonomy_block,
)


def test_migrate_tuple_signal_seed_shape():
    row = ["JUN 09", "paper", "Headline here", "osmo", 4]
    sig = migrate_tuple_signal(row)
    assert sig["date"] == "JUN 09"
    assert sig["channel"] == "paper"
    assert sig["headline"] == "Headline here"
    assert sig["caseId"] == "osmo"
    assert sig["delta"] == 4
    assert sig["provenance"] == "seed"
    assert sig["sources"] == []
    assert sig["taxonomy"]["intersection_ids"] == []
    assert sig["scores"]["extraction_confidence"] is None
    assert sig["scores"]["judge"] is None


def test_build_pipeline_signal_full():
    tax = {
        "blocker_classes": {
            "interface.efficiency": {"label": "Membrane / interface efficiency"},
            "material.limits": {"label": "Material limits"},
        }
    }
    cap = {
        "field": "Materials & Chem",
        "capability": "Better membranes",
        "blocker_classes": ["interface.efficiency", "material.limits"],
        "confidence": 0.72,
        "source_url": "http://arxiv.org/abs/2606.10001v1",
        "source_title": "Membrane paper",
        "source_id": "2606.10001v1",
    }
    case = {"id": "osmo", "title": "Osmotic Power", "blockerType": "Membrane / interface efficiency"}
    case_ids = ["interface.efficiency"]

    sig = build_pipeline_signal(
        date="JUN 12",
        cap=cap,
        case=case,
        case_class_ids=case_ids,
        tax=tax,
        delta=3,
        headline="Better membranes (cross-field: Materials & Chem)",
        judge_score=0.81,
    )
    assert sig["provenance"] == "pipeline"
    assert sig["caseId"] == "osmo"
    assert sig["delta"] == 3
    assert sig["sources"][0]["url"] == "http://arxiv.org/abs/2606.10001v1"
    assert sig["sources"][0]["arxiv_id"] == "2606.10001v1"
    assert "interface.efficiency" in sig["taxonomy"]["intersection_ids"]
    assert "Membrane / interface efficiency" in sig["taxonomy"]["intersection_labels"]
    assert sig["scores"]["extraction_confidence"] == 0.72
    assert sig["scores"]["judge"] == 0.81
    assert "Osmotic Power" in sig["rationale"]


def test_taxonomy_block_empty_intersection():
    block = taxonomy_block([], [], [], [])
    assert block["intersection_ids"] == []
    assert block["intersection_labels"] == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/saikiran/claude-projects/threadLine && python3 -m pytest tests/test_signals.py -v`

Expected: FAIL with `ModuleNotFoundError: No module named 'pipeline.signals'`

- [ ] **Step 3: Implement `pipeline/signals.py`**

```python
"""signals.py — canonical signal object shape for ThreadLine."""
from __future__ import annotations

from typing import Any


def taxonomy_block(
    intersection_ids: list[str],
    intersection_labels: list[str],
    capability_classes: list[str],
    case_classes: list[str],
) -> dict[str, list[str]]:
    return {
        "intersection_ids": sorted(intersection_ids),
        "intersection_labels": intersection_labels,
        "capability_classes": sorted(capability_classes),
        "case_classes": sorted(case_classes),
    }


def _labels_for_ids(tax: dict, ids: list[str]) -> list[str]:
    bc = tax.get("blocker_classes", {})
    out = []
    for i in sorted(ids):
        meta = bc.get(i)
        out.append(meta["label"] if meta else i)
    return out


def _sources_from_cap(cap: dict) -> list[dict[str, str]]:
    url = (cap.get("source_url") or "").strip()
    if not url:
        return []
    src: dict[str, str] = {"url": url}
    title = cap.get("source_title")
    if title:
        src["title"] = title
    sid = cap.get("source_id")
    if sid:
        src["arxiv_id"] = sid
    return [src]


def migrate_tuple_signal(row: list) -> dict[str, Any]:
    date, channel, headline, case_id, delta = row
    return {
        "date": date,
        "channel": channel,
        "headline": headline,
        "caseId": case_id,
        "delta": delta,
        "sources": [],
        "provenance": "seed",
        "taxonomy": taxonomy_block([], [], [], []),
        "scores": {"extraction_confidence": None, "judge": None},
    }


def build_rationale(
    field: str,
    intersection_labels: list[str],
    case_title: str,
) -> str:
    labels = ", ".join(intersection_labels) if intersection_labels else "related capabilities"
    return (
        f"New work in {field} advances {labels} — overlapping the blocker for “{case_title}”."
    )[:200]


def build_pipeline_signal(
    *,
    date: str,
    cap: dict,
    case: dict,
    case_class_ids: list[str],
    tax: dict,
    delta: int,
    headline: str,
    judge_score: float | None,
) -> dict[str, Any]:
    cap_ids = list(cap.get("blocker_classes") or [])
    case_ids = list(case_class_ids)
    inter = sorted(set(cap_ids) & set(case_ids))
    inter_labels = _labels_for_ids(tax, inter)
    sources = _sources_from_cap(cap)
    provenance = "pipeline" if sources else "unknown"
    return {
        "date": date,
        "channel": "paper",
        "headline": headline,
        "caseId": case["id"],
        "delta": delta,
        "sources": sources,
        "provenance": provenance,
        "taxonomy": taxonomy_block(inter, inter_labels, cap_ids, case_ids),
        "scores": {
            "extraction_confidence": cap.get("confidence"),
            "judge": judge_score,
        },
        "rationale": build_rationale(cap.get("field", ""), inter_labels, case["title"]),
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m pytest tests/test_signals.py -v`

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add pipeline/signals.py tests/
git commit -m "feat: add signal object builder and unit tests"
```

---

## Task 2: Migrate `data/signals.json`

**Files:**
- Create: `pipeline/migrate_signals.py`
- Modify: `data/signals.json`

- [ ] **Step 1: Add migration CLI**

Create `pipeline/migrate_signals.py`:

```python
"""One-shot migration: signals.json tuples -> object schema v1."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .signals import migrate_tuple_signal

ROOT = Path(__file__).resolve().parent.parent
SIGNALS = ROOT / "data" / "signals.json"


def migrate(data: list) -> list[dict]:
    out = []
    for row in data:
        if isinstance(row, dict):
            out.append(row)
        elif isinstance(row, (list, tuple)) and len(row) == 5:
            out.append(migrate_tuple_signal(list(row)))
        else:
            raise ValueError(f"Unrecognized signal row: {row!r}")
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="print count only")
    a = p.parse_args()
    raw = json.loads(SIGNALS.read_text())
    migrated = migrate(raw)
    if a.dry_run:
        print(f"Would migrate {len(migrated)} signals")
        return
    SIGNALS.write_text(json.dumps(migrated, indent=1))
    print(f"[migrate] wrote {len(migrated)} object signals -> {SIGNALS.name}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run migration**

Run: `python3 -m pipeline.migrate_signals`

Expected: `[migrate] wrote 19 object signals -> signals.json`

- [ ] **Step 3: Spot-check one row**

Run: `python3 -c "import json; s=json.load(open('data/signals.json')); print(s[0].keys()); print(s[0]['provenance'])"`

Expected: dict keys include `sources`, `taxonomy`, `scores`; `provenance` is `seed`

- [ ] **Step 4: Commit**

```bash
git add pipeline/migrate_signals.py data/signals.json
git commit -m "feat: migrate seed signals to object schema v1"
```

---

## Task 3: Emit object signals from `correlate.py`

**Files:**
- Modify: `pipeline/correlate.py:91-99`

- [ ] **Step 1: Update correlate imports and append logic**

At top of `pipeline/correlate.py`, add:

```python
from .signals import build_pipeline_signal
```

Replace the tuple append block (lines 91-95):

```python
            delta = max(1, min(5, round(cap.get("maturity", 2) * relevance)))
            cross = cap["field"] != case["from"]
            headline = (f"{cap['capability']}"
                        f"{' (cross-field: ' + cap['field'] + ')' if cross else ''}")
            judge_score = relevance if use_judge else None
            signals.append(build_pipeline_signal(
                date=now,
                cap=cap,
                case=case,
                case_class_ids=list(case_ids),
                tax=tax,
                delta=delta,
                headline=headline,
                judge_score=judge_score,
            ))
```

Remove the old line:
```python
            signals.append([now, "paper", headline, case["id"], delta])
```

- [ ] **Step 2: Dry-run pipeline smoke test**

Run: `python3 -m pipeline.run --dry-run 2>&1 | tail -5`

Expected: completes with `[build] wrote ...` and no Python traceback

- [ ] **Step 3: Commit**

```bash
git add pipeline/correlate.py
git commit -m "feat(correlate): emit provenance-rich signal objects"
```

---

## Task 4: `build_site.py` schema version

**Files:**
- Modify: `pipeline/build_site.py:21-27`

- [ ] **Step 1: Add meta block**

Replace payload dict in `run()` with:

```python
    payload = {
        "meta": {"schema_version": 1},
        "fields": json.loads((DATA / "fields.json").read_text()),
        "cases": json.loads((DATA / "cases.json").read_text()),
        "signals": json.loads((DATA / "signals.json").read_text()),
        "caps": json.loads((DATA / "capabilities.json").read_text()),
        "generated": __import__("datetime").datetime.utcnow().isoformat() + "Z",
    }
```

- [ ] **Step 2: Rebuild site**

Run: `python3 -m pipeline.build_site && python3 -c "import re,json; t=open('site/data.js').read(); d=json.loads(t.split('=',1)[1].strip().rstrip(';')); print(d['meta'])"`

Expected: `{'schema_version': 1}`

- [ ] **Step 3: Commit**

```bash
git add pipeline/build_site.py site/data.js
git commit -m "feat(build): expose schema_version in site payload"
```

---

## Task 5: UI — signal trust rendering

**Files:**
- Modify: `site/index.html` (CSS ~line 77, HTML ~329, JS ~610-640, ~749-778, ~839-867)

- [ ] **Step 1: Add CSS after `.sig .delta small` block (~line 76)**

```css
.sig-trust{margin-top:.35rem;font-size:.78rem;color:var(--muted)}
.sig-trust a{color:var(--signal)}
.sig-scores{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.25rem}
.sig-scores .chip-sc{
  font-family:'IBM Plex Mono';font-size:.62rem;letter-spacing:.06em;
  border:1px solid var(--line);border-radius:4px;padding:.12rem .4rem;color:var(--muted);
}
.sig-why summary{cursor:pointer;color:var(--modern);font-size:.78rem;list-style:none}
.sig-why summary::-webkit-details-marker{display:none}
.sig-why .ids{font-family:'IBM Plex Mono';font-size:.68rem;color:var(--muted);margin-top:.25rem}
.feed-empty{color:var(--muted);font-size:.9rem;font-style:italic;padding:1rem 0}
#methodology{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:1.2rem;margin-top:1rem}
#methodology h3{font-size:1rem;margin-bottom:.5rem;color:var(--signal)}
#methodology p{color:var(--muted);font-size:.88rem;margin-bottom:.5rem}
```

- [ ] **Step 2: Add methodology panel after feed list (line ~329)**

```html
  <div class="feed" id="feed-list"></div>
  <div id="methodology">
    <h3>How signals are assigned</h3>
    <p>ThreadLine matches new papers to stalled cases when their capability tags overlap the case’s blocker class in our taxonomy. A cheap LLM gate filters papers; an optional judge scores fit. Machine-assigned links can be wrong — verify against the primary source.</p>
    <p>Corrections and new cases are edited in git (<code>data/cases.json</code>, <code>data/signals.json</code>). Pre-schema seed signals may lack taxonomy trace; pipeline signals include full overlap metadata.</p>
  </div>
```

- [ ] **Step 3: Replace inline tuple fallback + add helpers (JS ~610)**

Replace the comment and `SIGNALS` constant block through feed rendering with:

```javascript
/* signals feed — object schema v1 (see meta.schema_version in data.js) */
const SIGNALS = TL.signals || [];

function signalCaseId(s){ return s.caseId; }
function signalDelta(s){ return s.delta; }

function renderSignalTrust(s){
  const src = (s.sources && s.sources[0]) ? s.sources[0] : null;
  const srcHtml = src
    ? `<a href="${src.url}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Source</a>`
    : `<span class="mono" style="font-size:.66rem">No primary link on file</span>`;
  const scores = [];
  if (s.scores && s.scores.extraction_confidence != null)
    scores.push(`<span class="chip-sc">conf ${Number(s.scores.extraction_confidence).toFixed(2)}</span>`);
  if (s.scores && s.scores.judge != null)
    scores.push(`<span class="chip-sc">judge ${Number(s.scores.judge).toFixed(2)}</span>`);
  else if (s.provenance === "pipeline")
    scores.push(`<span class="chip-sc">not judge-scored</span>`);
  const tax = s.taxonomy || {};
  const labels = (tax.intersection_labels || []).join(", ") || "(none on file — seed signal)";
  const ids = (tax.intersection_ids || []).join(", ") || "—";
  const rationale = s.rationale ? `<p style="margin-top:.25rem">${s.rationale}</p>` : "";
  return `<div class="sig-trust">${srcHtml}
    ${scores.length ? `<div class="sig-scores">${scores.join("")}</div>` : ""}
    <details class="sig-why" onclick="event.stopPropagation()">
      <summary>Why this matched</summary>
      <p>${labels}</p>
      <div class="ids">${ids}</div>
      ${rationale}
    </details></div>`;
}
```

- [ ] **Step 4: Replace feed loop (~628-640)**

```javascript
const feedEl = document.getElementById("feed-list");
if (!SIGNALS.length) {
  feedEl.innerHTML = '<p class="feed-empty">No signals yet. Run the pipeline or reset the demo to populate this feed.</p>';
} else {
  SIGNALS.forEach(s=>{
    const cid = signalCaseId(s);
    const c = CASES.find(x=>x.id===cid) || {title: cid};
    const row = document.createElement("div");
    row.className="sig"; row.onclick=()=>openCase(cid);
    const [m,d] = (s.date||"").split(" ");
    const delta = signalDelta(s);
    row.innerHTML = `
      <div class="date"><b>${d||""}</b>${m||""}</div>
      <div class="what">
        <span class="src">${s.channel||"signal"}</span>${s.headline} → <span class="case-ref">${c.title}</span>
        ${renderSignalTrust(s)}
      </div>
      <div class="delta ${delta>=0?"up":"dn"}">${delta>=0?"+":""}${delta}<small>revival score</small></div>`;
    feedEl.appendChild(row);
  });
}
```

- [ ] **Step 5: Update drawer sigRows (~749-778)**

Replace `sigRows` filter and map:

```javascript
  const sigRows = SIGNALS.filter(s=>signalCaseId(s)===id);
```

And the template block:

```javascript
    ${sigRows.length?`<div class="d-sub">recent signals</div>`+sigRows.map(s=>`
      <div style="font-size:.84rem;padding:.45rem 0;border-bottom:1px dashed var(--line)">
        <span class="mono" style="font-size:.66rem;color:var(--muted)">${s.date} · ${s.channel}</span><br>${s.headline}
        ${renderSignalTrust(s)}
        <span style="color:var(--modern);font-family:'Chakra Petch'"> ${signalDelta(s)>=0?"+":""}${signalDelta(s)}</span>
      </div>`).join(""):""}
```

- [ ] **Step 6: Fix ledger + movers tuple access (~839-867)**

Replace:

```javascript
const sigSum = SIGNALS.reduce((s,x)=>s+signalDelta(x),0);
```

And:

```javascript
SIGNALS.forEach(s=>{const id=signalCaseId(s);byCase[id]=(byCase[id]||0)+signalDelta(s);});
```

- [ ] **Step 7: Manual browser check**

Run: `cd site && python3 -m http.server 8765` (background)

Open `http://127.0.0.1:8765/` — feed shows 19 signals, “Why this matched” expands, no console errors.

- [ ] **Step 8: Commit**

```bash
git add site/index.html
git commit -m "feat(ui): render signal provenance, taxonomy, and scores"
```

---

## Task 6: Demo reset + Makefile (phase D)

**Files:**
- Create: `pipeline/demo_reset.py`
- Modify: `Makefile`
- Modify: `README.md`

- [ ] **Step 1: Create `pipeline/demo_reset.py`**

```python
"""Reset fixture ids so make demo re-ingests and correlates fresh pipeline signals."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIXTURE_PREFIX = "fix."


def run() -> None:
    seen_path = DATA / "seen_ids.json"
    seen = json.loads(seen_path.read_text()) if seen_path.exists() else []
    trimmed = [x for x in seen if not str(x).startswith(FIXTURE_PREFIX)]
    removed = len(seen) - len(trimmed)
    seen_path.write_text(json.dumps(sorted(trimmed), indent=1))
    (DATA / "inbox.json").write_text("[]")
    (DATA / "extracted_capabilities.json").write_text("[]")
    print(f"[demo_reset] removed {removed} fixture ids from seen_ids; cleared inbox + extracted caps")


if __name__ == "__main__":
    run()
```

- [ ] **Step 2: Update Makefile**

```makefile
.PHONY: install demo demo-reset site live live-small help

help:
	@echo "make install     — pip install -r requirements.txt"
	@echo "make demo        — offline pipeline + rebuild site/data.js"
	@echo "make demo-reset  — clear fixture seen_ids so demo re-ingests"
	@echo "make site        — rebuild site/data.js from data/*.json only"
	@echo "make live        — full live pipeline (needs network + LLM backend)"
	@echo "make live-small  — live pipeline, extract at most 25 papers + judge"

install:
	python3 -m pip install -r requirements.txt

demo-reset:
	python3 -m pipeline.demo_reset

demo: demo-reset
	python3 -m pipeline.run --dry-run

site:
	python3 -m pipeline.build_site

live:
	python3 -m pipeline.run --judge

live-small:
	python3 -m pipeline.run --judge --extract-limit 25
```

- [ ] **Step 3: Run full demo path**

Run: `make demo 2>&1 | tail -15`

Expected: ingest adds fixture items, extract keeps ≥1, correlate emits signals with `provenance: pipeline` and non-empty `sources` for fixture URLs, build succeeds.

Verify: `python3 -c "import json; s=[x for x in json.load(open('data/signals.json')) if x.get('provenance')=='pipeline']; print(len(s), s[-1]['sources'] if s else 'none')"`

- [ ] **Step 4: Add README section before Roadmap**

```markdown
## How to verify a signal

1. Open the **Source** link on the signal row (or the case drawer).
2. Read the abstract — does it plausibly advance the capability claimed in the headline?
3. Expand **Why this matched** — do the taxonomy labels align with the case’s blocker type?
4. If the signal looks wrong, edit or remove it in `data/signals.json` and open a PR; for systematic fixes, adjust `taxonomy.json` or pipeline prompts.
```

Also update Quick start to mention `make demo` runs `demo-reset` first.

- [ ] **Step 5: Commit**

```bash
git add pipeline/demo_reset.py Makefile README.md data/ site/data.js
git commit -m "feat: demo-reset target and live-small Makefile helpers"
```

---

## Task 7: Final acceptance

- [ ] **Step 1: Run unit tests**

Run: `python3 -m pytest tests/test_signals.py -v`

Expected: all pass

- [ ] **Step 2: Grep for tuple signal usage**

Run: `rg '\(\[date|s\[3\]|s\[4\]|s\[0\].*s\[1\]' site/index.html pipeline/ || true`

Expected: no matches for tuple indexing on signals (only object helpers)

- [ ] **Step 3: Full dry-run + serve**

Run: `make demo && cd site && python3 -m http.server 8765`

Expected: feed non-empty; at least one pipeline signal shows Source link + Why this matched

- [ ] **Step 4: Final commit if any stragglers**

Only if uncommitted fixes remain after acceptance steps.

---

## Spec coverage (self-review)

| Spec requirement | Task |
|------------------|------|
| Object signal schema | Task 1, 2, 3 |
| correlate provenance fields | Task 1, 3 |
| build_site schema_version | Task 4 |
| UI source / why / scores | Task 5 |
| Methodology copy | Task 5 |
| Seed migration provenance | Task 2 |
| Demo motion | Task 6 |
| Empty feed state | Task 5 |
| Makefile live-small | Task 6 |
| README verify section | Task 6 |
| Acceptance tests | Task 7 |

No TBD placeholders. Tuple branch removed from production UI path after Task 5.
