"""
build_site.py — Stage 5: publish data/*.json into site/data.js (+ lazy detail chunks).

The frontend keeps its inline data as a fallback, but if data.js is present
it takes precedence — so the pipeline's output drives the live site.

Since schema_version 2, the payload is split in two:
  * site/data.js carries a slim `cases` array with only the fields the
    initial page load needs — card rendering, search, the globe
    aggregation, and the ledger/movers (see CORE_CASE_FIELDS below).
  * The heavy per-case narrative fields (then/blocker/unlock/now/diff/
    impact/source_url/source_page — see DETAIL_CASE_FIELDS) are written to
    N chunk files, site/data-detail-0.js .. site/data-detail-<N-1>.js, each
    assigning into `window.THREADLINE_DETAILS`. index.html injects the
    right chunk as a <script> tag on demand when a case's drawer is opened
    (file:// pages can't use fetch()/XHR for this — CORS blocks it — so a
    <script> tag is the only lazy-load mechanism that still works offline).

This keeps the mandatory initial payload roughly an order of magnitude
smaller while the site stays 100% static and file://-openable.

Usage:
    python -m pipeline.build_site
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITE = ROOT / "site"

# Fields the initial page load needs: card rendering, search, globe
# aggregation, ledger/movers (see renderCards()/buildGlobe() in
# site/index.html). `stalled`/`field`/`impactScore`/`why_stalled` are the
# mined-schema equivalents of `era`/`from`/`score`/`blurb` —
# normalizeCase() in index.html falls back to them (o.era||o.stalled,
# o.from||o.field, o.score||o.impactScore, o.blurb||o.why_stalled) — so
# they must stay in the core bundle to match that fallback contract
# exactly. In the current data/cases.json every case already has
# `era`/`score` populated directly (the fallbacks never fire today), but
# carrying the mined-schema fields anyway keeps this file correct even if
# a future case-mining change stops duplicating them, at a small byte cost.
CORE_CASE_FIELDS = [
    "id", "title", "era", "stalled", "status", "score", "impactScore",
    "from", "field", "unlocks", "blurb", "why_stalled", "blockerType",
]
# Heavy narrative fields only needed once a case's drawer is opened
# (openCase() in site/index.html).
DETAIL_CASE_FIELDS = [
    "then", "blocker", "unlock", "now", "diff", "impact",
    "source_url", "source_page",
]
# `blocker` is detail-only (see above), so at initial page load — and for
# the rest of the session unless a case's drawer happens to have been
# opened — renderCards()'s free-text search in site/index.html has nothing
# to match against for blocker-only search terms. That silently drops
# matches for the ~69% of cases (curated schema) whose `blocker` text isn't
# also duplicated into `why_stalled`/`blurb`. Mined-schema cases already
# carry their full blocker-equivalent text in `why_stalled` (core), so this
# snippet only needs to cover the curated schema. Copy a short, cheap
# snippet of `blocker` into the core bundle so search stays correct and
# session-independent across the whole corpus without re-inflating the core
# bundle by the full ~3.6MB of blocker text.
BLOCKER_SNIPPET_LEN = 100
DETAIL_CHUNK_SIZE = 500


def _split_case(case: dict) -> tuple[dict, dict]:
    """Return (core, detail) sub-dicts of `case` for the slim bundle and its
    detail chunk, respectively. Keys not present in `case` are omitted
    rather than written as null, so index.html's normalizeCase() defaults
    apply exactly as they do today."""
    core = {k: case[k] for k in CORE_CASE_FIELDS if k in case}
    detail = {k: case[k] for k in DETAIL_CASE_FIELDS if k in case}
    blocker_text = case.get("blocker")
    if blocker_text:
        core["blockerSnippet"] = blocker_text[:BLOCKER_SNIPPET_LEN]
    return core, detail


def run(data_dir: Path | None = None, site_dir: Path | None = None) -> None:
    data_dir = data_dir or DATA
    site_dir = site_dir or SITE
    cases = json.loads((data_dir / "cases.json").read_text())

    n_chunks = max(1, -(-len(cases) // DETAIL_CHUNK_SIZE))  # ceil div, >=1 even if empty
    chunk_details: list[dict] = [{} for _ in range(n_chunks)]
    slim_cases = []
    for i, case in enumerate(cases):
        chunk_idx = i // DETAIL_CHUNK_SIZE
        core, detail = _split_case(case)
        core["_chunk"] = chunk_idx
        slim_cases.append(core)
        if detail:
            chunk_details[chunk_idx][case["id"]] = detail

    payload = {
        "meta": {"schema_version": 2, "detailChunks": n_chunks},
        "fields": json.loads((data_dir / "fields.json").read_text()),
        "cases": slim_cases,
        "signals": json.loads((data_dir / "signals.json").read_text()),
        "caps": json.loads((data_dir / "capabilities.json").read_text()),
        "generated": datetime.now(timezone.utc).replace(tzinfo=None).isoformat() + "Z",
    }
    out = site_dir / "data.js"
    out.write_text(
        "window.THREADLINE_DATA = "
        + json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        + ";\n"
    )

    for idx, details in enumerate(chunk_details):
        chunk_path = site_dir / f"data-detail-{idx}.js"
        chunk_path.write_text(
            "Object.assign(window.THREADLINE_DETAILS = window.THREADLINE_DETAILS || {}, "
            + json.dumps(details, separators=(",", ":"), ensure_ascii=False)
            + ");\n"
        )

    total_chunk_bytes = sum(
        (site_dir / f"data-detail-{i}.js").stat().st_size for i in range(n_chunks)
    )
    print(f"[build] wrote {out} ({out.stat().st_size} bytes, "
          f"{len(payload['cases'])} cases, {len(payload['signals'])} signals)")
    print(f"[build] wrote {n_chunks} detail chunk(s) under {site_dir} "
          f"({total_chunk_bytes} bytes total, ~{DETAIL_CHUNK_SIZE} cases/chunk)")


if __name__ == "__main__":
    run()
