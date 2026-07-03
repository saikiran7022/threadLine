"""
build_site.py — Stage 5: publish data/*.json into site/data.js (+ lazy detail chunks).

The frontend keeps its inline data as a fallback, but if data.js is present
it takes precedence — so the pipeline's output drives the live site.

Since schema_version 2, the payload is split in two:
  * site/data.js carries a slim `cases` array with only the fields the
    initial page load needs — card rendering, search, the globe
    aggregation, and the ledger/movers (see CORE_CASE_FIELDS below). Since
    schema_version 2 each case is written as a positional array (row) in
    `payload["meta"]["caseFields"]` column order rather than a JSON object
    with named keys per case — repeating ~13 key names (with their quotes
    and colons) across ~11k cases was ~19% of data.js's bytes, paid in full
    on every page load/JSON.parse since this file is opened via file://
    with no gzip. index.html zips `caseFields` back onto each row right
    after reading `TL.cases` so every other consumer keeps seeing plain
    case objects.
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
import re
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
# `blockerSnippet` isn't a field on the raw case dict — it's synthesized in
# _split_case() below from `blocker` — so it's appended after the raw core
# fields rather than living in CORE_CASE_FIELDS itself. `_chunk` (which
# detail chunk holds this case's heavy fields, assigned in
# _pack_detail_chunks()) always comes last. Together these give the exact
# column order of each row in the row-encoded `cases` array written to
# data.js (see CASE_ROW_FIELDS / payload["meta"]["caseFields"] below) —
# index.html zips this same list back onto each row to reconstruct a plain
# case object, so any change here must be mirrored there.
CASE_ROW_FIELDS = CORE_CASE_FIELDS + ["blockerSnippet", "_chunk"]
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
# Detail chunks are packed by BYTE SIZE, not by a fixed case count. A
# positional/fixed-count split (e.g. 500 cases/chunk) makes worst-case chunk
# size a function of where the text-rich curated cases happen to land in
# data/cases.json's order rather than of the data itself — on the real
# corpus this produced a >30x variance between chunks (~50KB vs ~1.58MB),
# meaning opening the drawer for a single unlucky case could pull ~1.6MB
# just to read <1KB of that case's detail text. Bounding by byte budget
# instead keeps the worst-case single-chunk download roughly the same
# order of magnitude regardless of which case is opened.
DETAIL_CHUNK_BYTE_BUDGET = 200_000  # ~200KB target ceiling per detail chunk file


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


def _validate_case_ids(cases: list[dict]) -> None:
    """Fail fast with an actionable message instead of letting a missing or
    duplicate `id` surface as an opaque KeyError deep inside the chunking
    loop, or (for duplicates) silently cross-contaminate detail data between
    two case objects that share an id (see module docstring / task notes)."""
    missing = [
        i for i, case in enumerate(cases)
        if not isinstance(case.get("id"), str) or not case.get("id")
    ]
    if missing:
        sample = ", ".join(
            f"index {i} (title={cases[i].get('title')!r})" for i in missing[:10]
        )
        more = f" and {len(missing) - 10} more" if len(missing) > 10 else ""
        raise ValueError(
            f"build_site: {len(missing)} case(s) missing a non-empty string "
            f"'id': {sample}{more}. Every case in data/cases.json must have "
            "a unique, non-empty 'id' before the site can be built."
        )
    seen: dict[str, int] = {}
    dupes: dict[str, list[int]] = {}
    for i, case in enumerate(cases):
        cid = case["id"]
        if cid in seen:
            dupes.setdefault(cid, [seen[cid]]).append(i)
        else:
            seen[cid] = i
    if dupes:
        detail = "; ".join(
            f"id={cid!r} at indices {idxs}" for cid, idxs in list(dupes.items())[:10]
        )
        raise ValueError(
            f"build_site: {len(dupes)} duplicate case id(s) found: {detail}. "
            "Duplicate ids cause the last-written case's detail data to "
            "silently overwrite the first's in the generated chunk, while "
            "both case objects remain in the core bundle — fix the "
            "upstream ingest/dedup step before rebuilding the site."
        )


def _pack_detail_chunks(cases: list[dict]) -> tuple[list[list], list[dict]]:
    """Assign each case a detail chunk index and return
    (slim_case_rows, chunk_details). Cases are packed in their existing
    order, greedily starting a new chunk once adding the next case's detail
    would push the current chunk's estimated byte size over
    DETAIL_CHUNK_BYTE_BUDGET. Cases with no heavy detail fields don't affect
    chunk boundaries at all — they're simply tagged with whichever chunk is
    currently open.

    Each slim case is emitted as a positional row (list), not an object —
    values in CASE_ROW_FIELDS order, with `None` (-> JSON `null`) standing
    in for any field the case doesn't have — rather than a dict with named
    keys, per payload["meta"]["caseFields"] (see module docstring)."""
    chunk_details: list[dict] = [{}]
    chunk_bytes = [0]
    slim_cases: list[list] = []
    for case in cases:
        core, detail = _split_case(case)
        chunk_idx = len(chunk_details) - 1
        if detail:
            entry_bytes = len(json.dumps(
                {case["id"]: detail}, separators=(",", ":"), ensure_ascii=False
            ).encode("utf-8"))
            # Only split if the current chunk already has content — a single
            # case whose own detail exceeds the budget still gets written
            # (alone) rather than looping forever trying to shrink it further.
            if chunk_bytes[chunk_idx] > 0 and (
                chunk_bytes[chunk_idx] + entry_bytes > DETAIL_CHUNK_BYTE_BUDGET
            ):
                chunk_details.append({})
                chunk_bytes.append(0)
                chunk_idx += 1
            chunk_details[chunk_idx][case["id"]] = detail
            chunk_bytes[chunk_idx] += entry_bytes
        row = [core.get(field) for field in CASE_ROW_FIELDS[:-1]]
        row.append(chunk_idx)
        slim_cases.append(row)
    return slim_cases, chunk_details


def _clean_stale_detail_chunks(site_dir: Path, n_chunks: int) -> None:
    """Remove data-detail-N.js files left over from a previous build that
    needed more chunks than the current one — otherwise a corpus shrinking
    (dedup, bad-record removal) silently leaves dead multi-hundred-KB files
    on disk forever, unreferenced by any `_chunk` index in the current
    data.js."""
    pattern = re.compile(r"^data-detail-(\d+)\.js$")
    for path in site_dir.glob("data-detail-*.js"):
        m = pattern.match(path.name)
        if m and int(m.group(1)) >= n_chunks:
            path.unlink()


def run(data_dir: Path | None = None, site_dir: Path | None = None) -> None:
    data_dir = data_dir or DATA
    site_dir = site_dir or SITE
    cases = json.loads((data_dir / "cases.json").read_text())

    _validate_case_ids(cases)
    slim_cases, chunk_details = _pack_detail_chunks(cases)
    n_chunks = len(chunk_details)

    payload = {
        "meta": {
            "schema_version": 2,
            "detailChunks": n_chunks,
            "caseFields": CASE_ROW_FIELDS,
        },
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

    # A previous build with a larger corpus may have written higher-numbered
    # data-detail-N.js chunk files than the current one needs — clean those
    # up so they don't accumulate as dead weight forever.
    _clean_stale_detail_chunks(site_dir, n_chunks)

    total_chunk_bytes = sum(
        (site_dir / f"data-detail-{i}.js").stat().st_size for i in range(n_chunks)
    )
    print(f"[build] wrote {out} ({out.stat().st_size} bytes, "
          f"{len(payload['cases'])} cases, {len(payload['signals'])} signals)")
    print(f"[build] wrote {n_chunks} detail chunk(s) under {site_dir} "
          f"({total_chunk_bytes} bytes total, ~{DETAIL_CHUNK_BYTE_BUDGET} byte budget/chunk)")


if __name__ == "__main__":
    run()
