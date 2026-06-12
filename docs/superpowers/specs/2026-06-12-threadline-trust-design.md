# ThreadLine — Trust & explainability (B) + thin ops/UX slice (D)

**Status:** Approved in brainstorming (2026-06-12).  
**Scope:** Signal provenance, match explanation, confidence surfacing, UI + pipeline contract changes; then a small bundle of demo/ops/empty-state improvements.  
**Out of scope (this spec):** New ingest sources (patents/news), embeddings, Neo4j, email/RSS automation, authenticated community API.

---

## 1. Goals

1. **Traceability:** Every signal that claims a paper moved a case should carry **primary source link(s)** where the pipeline had them (typically arXiv `source_url` / id from the capability record).
2. **Explainability:** A reader can see **why** the pipeline thought a capability matched a case: **taxonomy intersection** (capability `blocker_classes` ∩ case’s mapped classes), shown in plain language with ids available for verification.
3. **Honest uncertainty:** Show **extraction confidence** and **judge score** when present; omit or mark absent when not available—no invented precision.
4. **Credibility copy:** In-app (or in-page) **methodology** stating LLM limits and that humans can correct via git.
5. **Thin D (after B):** Demo reliability, empty states, Makefile helpers, README “how to verify a signal.”

---

## 2. Non-goals

- Real-time moderation UI or hosted submission backend.
- Guaranteeing every historical seed signal has retroactive URLs (backfill is best-effort; missing provenance is explicit).
- Changing taxonomy vocabulary in this phase (reuse existing `taxonomy.json` labels/ids).

---

## 3. Data model: `signals.json` v1 (object shape)

Replace the legacy 5-tuple with an **array of objects**. Canonical keys:

| Field | Type | Required | Notes |
|-------|------|----------|--------|
| `date` | string | yes | Same display convention as today (e.g. `JUN 09`). |
| `channel` | string | yes | Former tuple index 1 (`paper`, `pilot`, etc.). |
| `headline` | string | yes | Former index 2. |
| `caseId` | string | yes | Former index 3; stable case id from `cases.json`. |
| `delta` | number | yes | Former index 4; score bump. |
| `sources` | array | yes | List of `{ "url": string, "title"?: string, "arxiv_id"?: string }`. May be **empty** if unknown. |
| `provenance` | string | yes | Enum: `pipeline` \| `seed` \| `unknown`. Seed rows from hand-authored data use `seed`; live correlator uses `pipeline`; empty sources → `unknown` only if truly no URL was available. |
| `taxonomy` | object | yes | `{ "intersection_ids": string[], "intersection_labels": string[], "capability_classes": string[], "case_classes": string[] }`. |
| `scores` | object | yes | `{ "extraction_confidence": number \| null, "judge": number \| null }`. `judge` is null when `--judge` was not used for that correlation run. |
| `rationale` | string | no | One sentence; template-filled in correlate from intersection + case title, optional. |

**Ordering:** Preserve chronological sort of the feed (newest first or current order—match existing UI expectation; document in implementation plan).

**Migration:** Convert existing `data/signals.json` tuples to objects in one pass: `provenance: "seed"`, `sources: []`, `taxonomy` derived by re-running intersection logic offline **or** minimally populated with `intersection_*` empty and a flag `legacy_tuple: true` only if we cannot recompute—in **this spec we require** a one-time script or manual mapping so **no** `legacy_tuple` remains in committed data (prefer recomputing intersection from archived capabilities if still present, else from headline-only with explicit `provenance: "seed"` and empty taxonomy arrays with a README note).  

*Clarification for implementation:* If recomputation from history is impossible, seed signals use `taxonomy.intersection_ids: []` and `provenance: "seed"` plus methodology text “pre-schema signals lack machine taxonomy trace.”

---

## 4. Pipeline: `correlate.py`

When a match is accepted (after optional judge):

1. Build `sources` from the current **capability** dict: at minimum `source_url`, `source_title`, parsed `arxiv_id` from `source_id` if present.
2. Build `taxonomy`: compute **case_classes** from `case.blockerType` via existing label map; **capability_classes** from `cap.blocker_classes`; **intersection_ids** = sorted intersection; **intersection_labels** = human labels from taxonomy metadata.
3. Build `scores`: copy `cap.confidence` into `extraction_confidence`; if judge ran, store float in `judge`, else `null`.
4. Build optional `rationale` via fixed template, e.g.  
   `New work in {field} advances {intersection_labels join} — overlapping the blocker for “{case.title}”.`  
   Keep under ~200 characters; no second LLM call.

**Idempotency:** Existing “append signal, archive capability” behavior stays; only the emitted shape changes.

---

## 5. `build_site.py`

- Pass `signals` array through to `window.THREADLINE_DATA` without lossy conversion.
- Optionally add a `meta.schema_version: 1` field at root of payload for the frontend to branch once; if omitted, frontend detects objects vs tuples during transition—**this spec prefers** `schema_version: 1` after migration complete (no tuple branch in final state).

---

## 6. UI: `site/index.html`

- **Feed:** Parse object signals only (post-migration). Render **Source** link from `sources[0]` when present; if empty, show muted “No primary link on file.”
- **Why matched:** `<details>` or equivalent: show `intersection_labels` (primary) and ids in monospace; if arrays empty for seed, show methodology blurb.
- **Confidence:** Chip if `scores.extraction_confidence != null` or `scores.judge != null`; format as `conf 0.72` / `judge 0.81` or similar compact pattern.
- **Case detail / sigRows:** Same components for per-case signal list.
- **Methodology block:** Short section: pipeline steps, LLM fallibility, git-based human correction, link to README anchor.

**Accessibility:** Ensure disclosure controls are keyboard-focusable; contrast unchanged from theme.

---

## 7. Thin slice D (after B merges)

| Item | Description |
|------|-------------|
| Demo motion | Documented path or `make` target so a fresh clone can see a **non-empty** feed without live LLM (fixtures + optional temporary `seen_ids` / inbox reset in a **sandbox** subdir or env—exact choice in implementation plan). |
| Empty states | When filters yield zero cases or zero signals, show explanatory panel instead of blank grid. |
| Makefile | e.g. `make live-small` → `python -m pipeline.run --extract-limit 25` (and judge flag per preference). |
| README | “How to verify a signal”: open source link, read abstract, compare taxonomy section. |

---

## 8. Testing & acceptance

- `python -m pipeline.run --dry-run` completes; `build_site` emits valid JSON.
- Open `site/index.html` (or served `site/`): feed renders **≥1** signal with expanded details without console errors.
- Grep confirms **no** remaining tuple destructuring `([date,src,...])` for production signal path.
- Spot-check: one signal with non-empty `sources` opens correct arXiv page.

---

## 9. Risks & mitigations

| Risk | Mitigation |
|------|------------|
| Large `signals.json` | Objects are slightly larger; acceptable at current scale; revisit compression if >10k signals. |
| Broken links | External URLs may 404; still show what the pipeline saw at emit time. |
| Judge null confusion | UI copy: “Not judge-scored” when `judge` is null. |

---

## 10. Open decisions (resolved for v1 of this spec)

- **Schema:** Object-only post-migration; no long-term dual reader in frontend.
- **Seed data:** `provenance: "seed"`; taxonomy arrays may be empty with explicit copy in methodology.

---

## Self-review checklist (author)

- [x] No conflicting requirements vs “tuple vs object” — objects only after cutover.
- [x] Scope bounded to B + D; roadmap items explicitly excluded.
- [x] Ambiguity on empty taxonomy for seeds — explicit allowed state + copy.
- [x] No placeholder “TBD” left unresolved for core flow.
