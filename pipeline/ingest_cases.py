"""
ingest_cases.py — Stage 0b: mine candidate stalled-project cases from Wikipedia.

Feeds the *past* side of ThreadLine (cases.json is hand-curated and static;
this pipeline scales it). Four stages:

  1. discover — MediaWiki API: seed categories of cancelled/abandoned projects,
     one level of subcategory crawl, skipping pages already in the ledger.
  2. screen   — claude-haiku-4-5 one-word gate: real engineering/science effort
     stalled by a TECHNICAL or REGULATORY blocker (not funding, war, or company
     death alone). Bio/medical/cyber topics are excluded.
  3. extract  — claude-sonnet-4-6 emits JSON matching the cases.json schema;
     blockerType must equal a taxonomy label exactly or the page is rejected.
  4. dedupe   — fuzzy-title match against existing cases and candidates.

Output goes to data/case_candidates.json ONLY — never auto-published to
cases.json. Review with `python -m pipeline.review_cases`.

Crash-safe: ledger + candidates are flushed after every page; rerun resumes.

Usage:
    python -m pipeline.ingest_cases                  # default 40 pages
    python -m pipeline.ingest_cases --max-pages 10
    python -m pipeline.ingest_cases --discover-only  # no LLM calls, list pages
    python -m pipeline.ingest_cases --seed-file data/seed_cancelled_programs.json \\
        --seed-workers 4   # parallel Sonnet extracts (env: THREADLINE_SEED_WORKERS)
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES = DATA / "cases.json"
CANDIDATES = DATA / "case_candidates.json"
LEDGER = DATA / "seen_case_pages.json"


def _atomic_write_json(path: Path, data) -> None:
    """Write JSON to ``path`` atomically (tempfile in the same dir + os.replace).

    os.replace is atomic on POSIX and Windows, so a crash/kill mid-write
    (OOM, kill -9, container preemption, power loss) leaves the previous
    valid file completely untouched instead of a truncated/corrupt one that
    would raise json.JSONDecodeError on the next run's read — defeating the
    documented "crash-safe: flushed after every page; rerun resumes"
    guarantee. Mirrors embeddings.py's _flush_cache().
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=path.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(data, indent=1))
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "ThreadLine/0.1 (stalled-project case mining; contact: lingadallysaikiran001@gmail.com)"

GATE_MODEL = "claude-haiku-4-5"
EXTRACT_MODEL = "claude-sonnet-4-6"

SEED_CATEGORIES = [
    "Category:Abandoned civil aircraft projects",
    "Category:Abandoned civil engineering projects",
    "Category:Abandoned energy projects",
    "Category:Abandoned military projects",
    "Category:Cancelled aircraft projects",
    "Category:Cancelled nuclear power stations",
    "Category:Cancelled space launch vehicles",
    "Category:Cancelled spacecraft",
    "Category:Hyperloop",
    "Category:Proposed energy infrastructure",
    "Category:Proposed renewable energy power stations",
]

EXTRACT_CHAR_CAP = 6000
API_DELAY = 0.3  # politeness between MediaWiki requests

GATE_PROMPT = """You are a triage classifier for ThreadLine, which catalogs real science and
engineering projects that stalled because of a specific technical or regulatory
blocker — projects that could plausibly be REVIVED if that blocker dissolved.

Blocker taxonomy (label: description):
{taxonomy}

Wikipedia page title: {title}
Page text (truncated):
{text}

Answer YES only if ALL of these hold:
- The page describes a concrete engineering/science project, vehicle, plant,
  or technology effort that actually existed or was seriously developed.
- It stalled, was cancelled, or never reached deployment PRIMARILY because of
  a technical limitation or a regulatory/public-trust barrier matching the
  taxonomy above — not merely funding cuts, war, politics, or a company dying.
- It is NOT a biological/medical/pharmaceutical effort, a cyber/software
  exploit, or a pure weapons-effects program.

Reply with exactly one word: YES or NO."""

EXTRACT_PROMPT = """You are the case-extraction stage of ThreadLine. From a Wikipedia page about
a stalled engineering/science project, emit ONE JSON object matching our case
schema exactly. Respond ONLY with JSON, no markdown fences.

Blocker taxonomy labels (blockerType MUST be copied verbatim from this list):
{labels}

Fields (for "from" and "unlocks", use only these):
{fields}

Wikipedia page title: {title}
Page text (truncated):
{text}

Schema:
{{
  "id": "<short-lowercase-slug, 2-12 chars, letters/digits only>",
  "title": "<display title, plain language, not necessarily the page title>",
  "era": "<active years, e.g. '1957–1972'>",
  "status": "stalled",
  "score": <integer 30-45: how close revival feels today; be conservative>,
  "from": "<one field>",
  "unlocks": ["<0-2 fields whose advances could most plausibly revive it>"],
  "blurb": "<one punchy sentence ≤140 chars: what it was and the one thing that killed it>",
  "then": "<2-3 sentences: what the project was and achieved at its peak>",
  "blocker": "<2-3 sentences: the specific technical/regulatory wall, concrete numbers if available>",
  "blockerType": "<exactly one taxonomy label>",
  "unlock": "",
  "now": "",
  "impact": [["<short stat>", "<caption>"], ... 2-4 entries about why revival would matter],
  "diff": [["<aspect>", "<state then>", "<state today or '—'>"], ... 2-4 rows],
  "confidence": <0.0-1.0: how well this page fits ThreadLine's stalled-by-blocker pattern>
}}"""


# ---------- MediaWiki helpers ----------

def _api(params: dict) -> dict:
    qs = urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(f"{API}?{qs}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())
    # caller handles politeness delay


def _category_members(cat: str) -> tuple[list[str], list[str]]:
    """Return (page titles, subcategory titles) for one category."""
    pages: list[str] = []
    subcats: list[str] = []
    cont: dict = {}
    while True:
        data = _api({
            "action": "query", "list": "categorymembers", "cmtitle": cat,
            "cmlimit": "500", "cmtype": "page|subcat", **cont,
        })
        for m in data.get("query", {}).get("categorymembers", []):
            (subcats if m["ns"] == 14 else pages).append(m["title"])
        cont = data.get("continue", {})
        if not cont:
            break
        time.sleep(API_DELAY)
    return pages, subcats


def _page_text(title: str) -> str:
    data = _api({
        "action": "query", "prop": "extracts", "explaintext": "1",
        "redirects": "1", "titles": title,
    })
    pages = data.get("query", {}).get("pages", {})
    for p in pages.values():
        return (p.get("extract") or "")[:EXTRACT_CHAR_CAP]
    return ""


def discover(max_pages: int, ledger: dict) -> list[str]:
    """BFS seed categories + 1 level of subcats; return unseen page titles.

    Unseen pages are interleaved round-robin across seed categories so a small
    --max-pages run samples every domain instead of draining the first
    (largest) category for many runs.
    """
    per_seed: dict[str, list[str]] = {}
    seen_cats: set[str] = set()
    queue = [(c, 0, c) for c in SEED_CATEGORIES]
    while queue:
        cat, depth, seed = queue.pop(0)
        if cat in seen_cats:
            continue
        seen_cats.add(cat)
        try:
            pages, subcats = _category_members(cat)
        except Exception as e:
            print(f"[cases] WARN category {cat}: {e}")
            continue
        print(f"[cases] {cat}: {len(pages)} pages, {len(subcats)} subcats")
        bucket = per_seed.setdefault(seed, [])
        for t in pages:
            if t not in ledger and t not in bucket and not t.startswith("List of"):
                bucket.append(t)
        if depth < 1:
            queue.extend((s, depth + 1, seed) for s in subcats)
        time.sleep(API_DELAY)

    titles: list[str] = []
    buckets = [b for b in per_seed.values() if b]
    while buckets and len(titles) < max_pages:
        for b in list(buckets):
            if b:
                t = b.pop(0)
                if t not in titles:
                    titles.append(t)
            if not b:
                buckets.remove(b)
            if len(titles) >= max_pages:
                break
    return titles


# ---------- validation & dedupe ----------

CASE_KEYS = ["id", "title", "era", "status", "score", "from", "unlocks", "blurb",
             "then", "blocker", "blockerType", "unlock", "now", "impact", "diff"]


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


DEDUPE_PROMPT = """Are these two names the SAME stalled project/technology effort,
or different ones?
A: {a}
B: {b}
Reply with exactly one word: SAME or DIFFERENT."""


_TOKEN_MIN_LEN = 4


def _title_tokens(title: str) -> set[str]:
    """Normalized whitespace tokens (len >= 4) used for the dedupe prefilter."""
    return {w for w in _norm(title).split() if len(w) >= _TOKEN_MIN_LEN}


def _build_dup_index(existing: list[str]) -> dict[str, set[int]]:
    """Inverted index: token -> indices into ``existing`` whose title contains it.

    Built once per run() / run_from_seed() invocation and reused (and grown in
    place via ``_add_to_dup_index``) across every candidate checked in that
    run, so the expensive SequenceMatcher pass only runs against titles that
    plausibly overlap instead of the entire (potentially 10k+) existing list.
    """
    index: dict[str, set[int]] = {}
    for i, e in enumerate(existing):
        for tok in _title_tokens(e):
            index.setdefault(tok, set()).add(i)
    return index


def _add_to_dup_index(index: dict[str, set[int]], title: str, idx: int) -> None:
    for tok in _title_tokens(title):
        index.setdefault(tok, set()).add(idx)


def _is_dup(title: str, existing: list[str], index: dict[str, set[int]] | None = None) -> bool:
    """Fuzzy-dedupe ``title`` against ``existing`` titles.

    When ``index`` (see ``_build_dup_index``) is supplied, only titles that
    share at least one normalized token (len >= 4) with ``title`` are run
    through SequenceMatcher — falling back to a full scan only when no token
    overlaps at all, which is rare for genuine near-duplicates. Without an
    index, behavior is unchanged: every existing title is compared (used by
    tests and any one-off caller that doesn't maintain an index).
    """
    if not existing:
        return False
    n = _norm(title)
    if index is not None:
        cand_idx: set[int] = set()
        for tok in _title_tokens(title):
            cand_idx |= index.get(tok, set())
        candidates = [existing[i] for i in cand_idx if i < len(existing)] if cand_idx else existing
    else:
        candidates = existing
    best = 0.0
    best_match = ""
    for e in candidates:
        ratio = difflib.SequenceMatcher(None, n, _norm(e)).ratio()
        if ratio > best:
            best, best_match = ratio, e
    if best >= 0.82:
        return True
    if best < 0.60:
        return False
    try:
        reply = llm.ask_role("gate", DEDUPE_PROMPT.format(a=title, b=best_match), 5)
        return reply.strip().upper().startswith("S")
    except Exception:
        return best >= 0.82


def _validate(rec: dict, tax: dict, used_ids: set[str]) -> str | None:
    """Coerce in place; return an error string to reject, else None."""
    missing = [k for k in CASE_KEYS if k not in rec]
    if missing:
        return f"missing keys {missing}"
    labels = {m["label"] for m in tax["blocker_classes"].values()}
    if rec["blockerType"] not in labels:
        return f"blockerType {rec['blockerType']!r} not a taxonomy label"
    if rec["from"] not in tax["fields"]:
        return f"from {rec['from']!r} not a known field"
    rec["title"] = str(rec.get("title") or "").strip()
    if not rec["title"]:
        return "empty title"
    rec["unlocks"] = [f for f in (rec.get("unlocks") or []) if f in tax["fields"]][:2]
    rec["status"] = "stalled"
    rec["unlock"] = ""
    rec["now"] = ""
    try:
        rec["score"] = max(30, min(45, int(rec["score"])))
    except (TypeError, ValueError):
        rec["score"] = 30
    rec["id"] = re.sub(r"[^a-z0-9]", "", str(rec["id"]).lower())[:12] or "case"
    base = rec["id"]
    n = 2
    while rec["id"] in used_ids:
        rec["id"] = f"{base}{n}"
        n += 1
    rec["impact"] = [list(map(str, row))[:2] for row in (rec.get("impact") or []) if len(row) >= 2][:4]
    rec["diff"] = [list(map(str, row))[:3] for row in (rec.get("diff") or []) if len(row) >= 3][:4]
    return None


# ---------- main ----------

def run(max_pages: int = 40, discover_only: bool = False) -> list[dict]:
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    cases = json.loads(CASES.read_text()) if CASES.exists() else []
    candidates = json.loads(CANDIDATES.read_text()) if CANDIDATES.exists() else []
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}

    pages = discover(max_pages, ledger)
    print(f"[cases] discovered {len(pages)} unseen pages (cap {max_pages})")
    if discover_only:
        for t in pages:
            print(f"  - {t}")
        return candidates

    print(f"[cases] LLM backend: {llm.backend()}")
    tax_text = "\n".join(f"- {m['label']}: {m['description']}"
                         for m in tax["blocker_classes"].values())
    labels_text = "\n".join(f"- {m['label']}" for m in tax["blocker_classes"].values())
    existing_titles = [c.get("title", "") for c in cases] + [c.get("title", "") for c in candidates]
    used_ids = {c["id"] for c in cases if c.get("id")} | {c["id"] for c in candidates if c.get("id")}
    dup_index = _build_dup_index(existing_titles)

    def _flush() -> None:
        _atomic_write_json(CANDIDATES, candidates)
        _atomic_write_json(LEDGER, ledger)

    kept = gated = rejected = 0
    for i, title in enumerate(pages, 1):
        try:
            text = _page_text(title)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            # Wikipedia network hiccups are transient and page-scoped — mirror
            # discover()'s tolerance of the same class of API errors instead
            # of aborting the whole run over one flaky page.
            print(f"[cases] WARN network error fetching {title!r}: {e}")
            ledger[title] = "network_error"
            _flush()
            continue
        time.sleep(API_DELAY)
        if len(text) < 400:
            ledger[title] = "too_short"
            _flush()
            continue

        try:
            gate = llm.ask_role("gate", GATE_PROMPT.format(
                taxonomy=tax_text, title=title, text=text[:2500]), 5)
            if not gate.upper().startswith("Y"):
                gated += 1
                ledger[title] = "gated_out"
                _flush()
                continue
            raw = llm.ask_role("extract", EXTRACT_PROMPT.format(
                labels=labels_text, fields=", ".join(tax["fields"]),
                title=title, text=text), 1500)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            _flush()
            print(f"[cases] ABORT after {i - 1}/{len(pages)} pages: {e}")
            print(f"[cases] progress saved — {kept} candidates kept; rerun to resume")
            raise SystemExit(1)

        raw = re.sub(r"^```(json)?|```$", "", raw, flags=re.M).strip()
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            print(f"[cases] WARN unparsable JSON for {title!r}, skipping")
            ledger[title] = "error"
            _flush()
            continue

        try:
            err = _validate(rec, tax, used_ids)
        except Exception as e:
            rejected += 1
            ledger[title] = f"rejected: validation error: {e}"
            print(f"[cases] {i}/{len(pages)} reject {title!r}: validation error: {e}")
            _flush()
            continue
        if err:
            rejected += 1
            ledger[title] = f"rejected: {err}"
            print(f"[cases] {i}/{len(pages)} reject {title!r}: {err}")
            _flush()
            continue
        if _is_dup(rec["title"], existing_titles, dup_index):
            rejected += 1
            ledger[title] = "duplicate"
            print(f"[cases] {i}/{len(pages)} dup {rec['title']!r}")
            _flush()
            continue

        rec["source_page"] = title
        rec["source_url"] = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        candidates.append(rec)
        _add_to_dup_index(dup_index, rec["title"], len(existing_titles))
        existing_titles.append(rec["title"])
        used_ids.add(rec["id"])
        ledger[title] = "candidate"
        kept += 1
        print(f"[cases] {i}/{len(pages)} CANDIDATE {rec['title']} "
              f"[{rec['blockerType']}] conf={rec.get('confidence', '?')}")
        _flush()

    _flush()
    print(f"[cases] done: {kept} candidates, {gated} gated out, {rejected} rejected "
          f"-> {CANDIDATES.name} ({len(candidates)} total). "
          f"Review with: python -m pipeline.review_cases")
    return candidates


EXTRACT_FROM_SEED_PROMPT = """You are the case-extraction stage of ThreadLine. From a curated entry about
a stalled/cancelled engineering/science program, emit ONE JSON object matching
our case schema exactly. Respond ONLY with JSON, no markdown fences.

Blocker taxonomy labels (blockerType MUST be copied verbatim from this list):
{labels}

Fields (for "from" and "unlocks", use only these):
{fields}

Entry:
  Name: {name}
  Era: {era}
  Field: {field}
  Blocker reason: {blocker_reason}
  Why stalled: {why_stalled}
  Wikipedia URL: {wikipedia_url}
  Notes: {notes}

Schema:
{{
  "id": "<short-lowercase-slug, 2-12 chars, letters/digits only>",
  "title": "<display title, plain language, not necessarily the entry name>",
  "era": "<active years, e.g. '1957-1972'>",
  "status": "stalled",
  "score": <integer 30-45: how close revival feels today; be conservative>,
  "from": "<one field from the list above>",
  "unlocks": ["<0-2 fields whose advances could most plausibly revive it>"],
  "blurb": "<one punchy sentence ≤140 chars: what it was and the one thing that killed it>",
  "then": "<2-3 sentences: what the project was and achieved at its peak>",
  "blocker": "<2-3 sentences: the specific technical/regulatory wall, concrete numbers if available>",
  "blockerType": "<exactly one taxonomy label from the list above>",
  "unlock": "",
  "now": "",
  "impact": [["<short stat>", "<caption>"], ... 2-4 entries about why revival would matter],
  "diff": [["<aspect>", "<state then>", "<state today or '—'>"], ... 2-4 rows],
  "confidence": <0.0-1.0: how well this entry fits ThreadLine's stalled-by-blocker pattern>
}}"""


def _seed_extract_prompt(seed: dict, tax: dict, labels_text: str) -> str:
    """Build the Sonnet JSON prompt for one curated seed row."""
    return EXTRACT_FROM_SEED_PROMPT.format(
        labels=labels_text,
        fields=", ".join(tax["fields"]),
        name=seed.get("name", ""),
        era=seed.get("era", ""),
        field=seed.get("field", ""),
        blocker_reason=seed.get("blocker_reason", ""),
        why_stalled=seed.get("why_stalled", ""),
        wikipedia_url=seed.get("wikipedia_url", ""),
        notes=seed.get("notes", ""),
    )


def _resolve_seed_workers(seed_workers: int | None) -> int:
    """Parallel LLM workers for curated seeds (I/O-bound; default 4, max 32)."""
    if seed_workers is not None:
        n = int(seed_workers)
    else:
        n = int(os.environ.get("THREADLINE_SEED_WORKERS", "4"))
    return max(1, min(n, 32))


def run_from_seed(seed_file: str, seed_workers: int | None = None) -> list[dict]:
    """Load cancelled-program seeds and convert them via LLM to case candidates.

    Reads a JSON file of seed entries (name, era, field, blocker_reason,
    why_stalled, wikipedia_url, notes), feeds each through the LLM extractor,
    validates, deduplicates, and writes candidates to data/case_candidates.json.

    Up to ``seed_workers`` concurrent LLM extractions (default from env
    ``THREADLINE_SEED_WORKERS``, else 4; clamped 1–32). Parse, dedupe, and disk
    writes stay serialized under a lock so ``used_ids`` / ledger stay consistent.

    Crash-safe: ledger and candidates are flushed after every entry.
    """
    seed_path = Path(seed_file)
    if not seed_path.exists():
        print(f"[cases-github] seed file not found: {seed_file}")
        return []

    seeds = json.loads(seed_path.read_text())
    n_workers = _resolve_seed_workers(seed_workers)
    print(f"[cases-github] loaded {len(seeds)} seed entries from {seed_path.name} "
          f"(extract workers={n_workers})")

    tax = json.loads((ROOT / "taxonomy.json").read_text())
    cases = json.loads(CASES.read_text()) if CASES.exists() else []
    candidates = json.loads(CANDIDATES.read_text()) if CANDIDATES.exists() else []
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}

    labels_text = "\n".join(f"- {m['label']}" for m in tax["blocker_classes"].values())

    existing_titles = [c.get("title", "") for c in cases] + [c.get("title", "") for c in candidates]
    used_ids = {c["id"] for c in cases if c.get("id")} | {c["id"] for c in candidates if c.get("id")}
    dup_index = _build_dup_index(existing_titles)

    def _flush() -> None:
        _atomic_write_json(CANDIDATES, candidates)
        _atomic_write_json(LEDGER, ledger)

    kept = rejected = 0
    work: list[tuple[int, dict]] = []
    for i, seed in enumerate(seeds, 1):
        title = seed.get("name", "")
        if title in ledger:
            print(f"[cases-github] {i}/{len(seeds)} skip '{title}': already in ledger")
            continue
        work.append((i, seed))

    if not work:
        _flush()
        print(f"[cases-github] done: {kept} candidates, {rejected} rejected "
              f"-> {CANDIDATES.name} ({len(candidates)} total). "
              f"Review with: python -m pipeline.review_cases")
        return candidates

    lock = threading.Lock()

    def _llm_extract(idx: int, seed: dict) -> tuple[int, dict, str]:
        """Runs in worker thread — LLM only."""
        prompt = _seed_extract_prompt(seed, tax, labels_text)
        raw = llm.ask_role("extract", prompt, 1500)
        return idx, seed, raw

    def _finalize(idx: int, seed: dict, raw: str, done_n: int, n_work: int) -> None:
        """Parse, validate, dedupe, append — must hold ``lock``."""
        nonlocal kept, rejected
        title = seed.get("name", "")
        raw_clean = re.sub(r"^```(json)?|```$", "", raw, flags=re.M).strip()
        try:
            rec = json.loads(raw_clean)
        except json.JSONDecodeError:
            print(f"[cases-github] {done_n}/{n_work} (seed {idx}/{len(seeds)}) "
                  f"WARN unparsable JSON for '{title}', skipping")
            ledger[title] = "error"
            _flush()
            return

        try:
            err = _validate(rec, tax, used_ids)
        except Exception as e:
            rejected += 1
            ledger[title] = f"rejected: validation error: {e}"
            print(f"[cases-github] {done_n}/{n_work} (seed {idx}/{len(seeds)}) "
                  f"reject '{title}': validation error: {e}")
            _flush()
            return
        if err:
            rejected += 1
            ledger[title] = f"rejected: {err}"
            print(f"[cases-github] {done_n}/{n_work} (seed {idx}/{len(seeds)}) "
                  f"reject '{title}': {err}")
            _flush()
            return
        if _is_dup(rec["title"], existing_titles, dup_index):
            rejected += 1
            ledger[title] = "duplicate"
            print(f"[cases-github] {done_n}/{n_work} (seed {idx}/{len(seeds)}) "
                  f"dup '{rec['title']}'")
            _flush()
            return

        rec["source_page"] = title
        rec["source_url"] = seed.get("wikipedia_url", "")
        candidates.append(rec)
        _add_to_dup_index(dup_index, rec["title"], len(existing_titles))
        existing_titles.append(rec["title"])
        used_ids.add(rec["id"])
        ledger[title] = "candidate"
        kept += 1
        print(f"[cases-github] {done_n}/{n_work} (seed {idx}/{len(seeds)}) "
              f"CANDIDATE {rec['title']} [{rec['blockerType']}] "
              f"conf={rec.get('confidence', '?')}")
        _flush()

    n_work = len(work)
    if n_workers <= 1:
        done_n = 0
        for idx, seed in work:
            done_n += 1
            title = seed.get("name", "")
            try:
                _, _, raw = _llm_extract(idx, seed)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                _flush()
                print(f"[cases-github] ABORT at seed {idx}/{len(seeds)} '{title}': {e}")
                print(f"[cases-github] progress saved — {kept} candidates kept; rerun to resume")
                raise SystemExit(1) from e
            with lock:
                _finalize(idx, seed, raw, done_n, n_work)
    else:
        futures = {}
        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            for idx, seed in work:
                futures[pool.submit(_llm_extract, idx, seed)] = (idx, seed)
            done_n = 0
            try:
                for fut in as_completed(futures):
                    idx, seed = futures[fut]
                    title = seed.get("name", "")
                    try:
                        _, _, raw = fut.result()
                    except KeyboardInterrupt:
                        pool.shutdown(wait=False, cancel_futures=True)
                        raise
                    except Exception as e:
                        pool.shutdown(wait=False, cancel_futures=True)
                        with lock:
                            _flush()
                        print(f"[cases-github] ABORT at seed {idx}/{len(seeds)} '{title}': {e}")
                        print(f"[cases-github] progress saved — {kept} candidates kept; "
                              "rerun to resume")
                        raise SystemExit(1) from e
                    with lock:
                        done_n += 1
                        _finalize(idx, seed, raw, done_n, n_work)
            except KeyboardInterrupt:
                pool.shutdown(wait=False, cancel_futures=True)
                raise

    _flush()
    print(f"[cases-github] done: {kept} candidates, {rejected} rejected "
          f"-> {CANDIDATES.name} ({len(candidates)} total). "
          f"Review with: python -m pipeline.review_cases")
    return candidates


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--max-pages", type=int, default=40,
                   help="max unseen Wikipedia pages to process this run")
    p.add_argument("--discover-only", action="store_true",
                   help="list discovered pages, no LLM calls")
    p.add_argument("--seed-file", type=str, default=None, metavar="PATH",
                   help="load seed cancelled programs from JSON instead of Wikipedia")
    p.add_argument(
        "--seed-workers",
        type=int,
        default=None,
        metavar="N",
        help="parallel LLM extracts for --seed-file (default: THREADLINE_SEED_WORKERS or 4)",
    )
    a = p.parse_args()
    if a.seed_file:
        run_from_seed(a.seed_file, seed_workers=a.seed_workers)
    else:
        run(a.max_pages, a.discover_only)
