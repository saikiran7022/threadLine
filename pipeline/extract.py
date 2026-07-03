"""
extract.py — Stage 2: tag inbox items with capabilities & blocker classes.

Tiered routing (same pattern as your claude-router):
  1. GATE   (claude-haiku-4-5)  — cheap yes/no: is this paper a capability
     signal relevant to any blocker class in the taxonomy?
  2. EXTRACT (claude-sonnet-4-6) — structured JSON: capability summary,
     originating field, matched blocker classes, maturity 1–5.

Live mode uses ANTHROPIC_API_KEY (SDK) when set, otherwise falls back to the
`claude` CLI (Pro/Max subscription) — see pipeline/llm.py. --dry-run uses a
keyword heuristic instead so the pipeline is testable offline.

Usage:
    python -m pipeline.extract
    python -m pipeline.extract --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INBOX = DATA / "inbox.json"
CAPS_OUT = DATA / "extracted_capabilities.json"


def _atomic_write_json(path: Path, data) -> None:
    """Write JSON to ``path`` atomically (tempfile in the same dir + os.replace).

    os.replace is atomic on POSIX and Windows, so a crash/kill mid-write
    (OOM, kill -9, container preemption, power loss) leaves the previous
    valid file completely untouched instead of a truncated/corrupt one that
    would raise json.JSONDecodeError on the next run's read. Mirrors
    embeddings.py's _flush_cache().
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

# Model selection now lives in llm.py role chains ("gate", "extract"); override
# via pipeline/llm_config.json or THREADLINE_GATE / THREADLINE_EXTRACT env vars.
# These constants are the documented defaults only.
GATE_MODEL = "claude-haiku-4-5"
EXTRACT_MODEL = "claude-sonnet-4-6"

GATE_PROMPT_ACADEMIC = """You are a triage classifier for ThreadLine, a system that matches new
technical capabilities to blockers of stalled science/engineering projects.

Blocker taxonomy (id: description):
{taxonomy}

Paper title: {title}
Abstract: {abstract}

Question: does this paper plausibly ADVANCE a capability relevant to ANY blocker
class above? Reply with exactly one word: YES or NO."""

GATE_PROMPT_NON_ACADEMIC = """You are a triage classifier for ThreadLine, a system that matches new
technical capabilities to blockers of stalled science/engineering projects.

Blocker taxonomy (id: description):
{taxonomy}

Source: {title}
Content: {content}

This is NOT an academic paper — it's a news article, blog post, or project
description. Question: does this item describe a REAL technical advancement
(not hype, not a funding announcement, not a policy statement) that plausibly
removes or weakens any blocker class above?

Requirements for YES:
- A concrete technical result is described (e.g., "achieved 40% efficiency",
  "demonstrated new alloy", "first flight test completed")
- It maps to at least one taxonomy blocker class
- It is NOT a rehash of well-known progress, a funding round announcement,
  a regulatory policy change, or pure speculation

Reply with exactly one word: YES or NO."""

EXTRACT_PROMPT = """You are the extraction stage of ThreadLine. Given a paper, emit a JSON
object describing the capability it advances, mapped onto our taxonomy.

Blocker taxonomy (id: description):
{taxonomy}

Fields (choose the single best originating field):
{fields}

Paper title: {title}
Abstract: {abstract}

Respond ONLY with JSON, no markdown fences, matching exactly this schema:
{{
  "capability": "<one-sentence plain-language statement of what this makes newly possible>",
  "field": "<one field from the list>",
  "blocker_classes": ["<taxonomy ids this capability could help dissolve>"],
  "maturity": <1-5: 1=theory, 2=lab demo, 3=prototype, 4=pilot/field, 5=commercial>,
  "confidence": <0.0-1.0>
}}"""


def _taxonomy_text(tax: dict) -> str:
    return "\n".join(f"- {k}: {v['description']}" for k, v in tax["blocker_classes"].items())


def _gate_prompt(source_type: str, taxonomy_text: str, item: dict) -> str:
    """Return the appropriate gate prompt for this source type."""
    title = item.get("title", "")
    abstract = (item.get("abstract") or "")[:2000]
    if source_type in ("rss", "github_archived"):
        return GATE_PROMPT_NON_ACADEMIC.format(taxonomy=taxonomy_text, title=title, content=abstract)
    else:
        return GATE_PROMPT_ACADEMIC.format(taxonomy=taxonomy_text, title=title, abstract=abstract)


# ---------- offline heuristic for --dry-run ----------
KEYWORD_MAP = {
    "energy.density": ["battery", "anode", "cathode", "solid-state electrolyte", "energy density"],
    "compute.cost": ["gpu", "accelerator", "training efficiency", "inference cost", "surrogate model"],
    "material.limits": ["alloy", "composite", "corrosion", "thin film", "membrane material", "strength-to-weight"],
    "extraction.cost": ["drilling", "borehole", "subsurface", "rock penetration"],
    "interface.efficiency": ["membrane", "photovoltaic", "thermophotovoltaic", "junction efficiency", "nanofluidic"],
    "regulation.trust": ["certification", "licensing", "digital twin evidence"],
    "manufacturing.precision": ["roll-to-roll", "additive manufacturing", "nanofabrication", "wafer-scale"],
    "sensing.observability": ["fiber-optic sensing", "distributed sensing", "in-situ monitoring"],
    "autonomy.control": ["autonomous flight", "model predictive control", "reinforcement learning control"],
    "forecasting.uncertainty": ["weather forecasting", "nowcasting", "uncertainty quantification"],
}


def _heuristic_extract(item: dict, tax: dict) -> dict | None:
    text = (item["title"] + " " + item["abstract"]).lower()
    hits = [bc for bc, kws in KEYWORD_MAP.items() if any(k in text for k in kws)]
    if not hits:
        return None
    field = tax["arxiv_categories"].get(item.get("category", ""), "Computing & AI")
    field = field.split("->")[-1].strip()
    if field not in tax["fields"]:
        field = "Computing & AI"
    return {
        "capability": item["title"][:160],
        "field": field,
        "blocker_classes": hits,
        "maturity": 2,
        "confidence": 0.6,
    }


def _coerce_confidence(value) -> float:
    """Best-effort float coercion for the LLM's 'confidence' field.

    Real LLMs occasionally emit a quoted number (e.g. "0.8") despite the
    prompt schema comment <0.0-1.0>; comparing that string against a float
    min_confidence threshold raises TypeError. Treat anything unparsable as
    0.0 (lowest confidence) rather than crashing the aggregation loop.
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _resolve_extract_workers(workers: int | None) -> int:
    """Parallel gate/extract LLM workers (I/O-bound; default 5, max 32)."""
    if workers is not None:
        n = int(workers)
    else:
        n = int(os.environ.get("THREADLINE_EXTRACT_WORKERS", "5"))
    return max(1, min(n, 32))


def run(dry_run: bool, limit: int | None = None, min_confidence: float = 0.0,
        extract_workers: int | None = None) -> list[dict]:
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    # Full snapshot so --dry-run never mutates the real harvest queue on disk.
    inbox_full = json.loads(INBOX.read_text()) if INBOX.exists() else []
    out = json.loads(CAPS_OUT.read_text()) if CAPS_OUT.exists() else []
    if limit:
        work_slice, rest_after_work = inbox_full[:limit], inbox_full[limit:]
    else:
        work_slice, rest_after_work = inbox_full, []

    tax_text = _taxonomy_text(tax)
    kept = skipped = low_confidence = 0
    source_stats: dict[str, dict] = {}
    total = len(work_slice)

    if dry_run:
        pending = list(work_slice)

        def _flush(pend: list[dict]) -> None:
            _atomic_write_json(CAPS_OUT, out)
            _atomic_write_json(INBOX, inbox_full)

        while pending:
            item = pending[0]
            source_type = item.get("source", "unknown")
            source_stats.setdefault(source_type, {"gated": 0, "kept": 0, "skipped_confidence": 0})
            try:
                rec = _heuristic_extract(item, tax)
            except (KeyError, TypeError):
                # Malformed item (missing/None id, title, or abstract) — skip
                # like a "gated" item rather than crashing the whole --dry-run
                # batch, mirroring the live path's 'malformed' handling.
                print(f"[extract] WARN malformed item (missing id/title/abstract) for {item.get('id')}, skipping")
                skipped += 1
                source_stats[source_type]["gated"] += 1
                pending.pop(0)
                continue
            if rec is None:
                skipped += 1
                source_stats[source_type]["gated"] += 1
                pending.pop(0)
                continue

            if min_confidence > 0.0 and rec.get("confidence", 0) < min_confidence:
                low_confidence += 1
                source_stats[source_type]["skipped_confidence"] += 1
                pending.pop(0)
                continue

            try:
                rec.update({"source_id": item["id"], "source_url": item.get("url", ""),
                            "source_title": item["title"], "published": item.get("published", ""),
                            "source": source_type})
            except KeyError:
                print(f"[extract] WARN malformed item (missing id/title) for {item.get('id')}, skipping")
                skipped += 1
                source_stats[source_type]["gated"] += 1
                pending.pop(0)
                continue
            out.append(rec)
            kept += 1
            source_stats[source_type]["kept"] += 1
            pending.pop(0)

        _flush(pending)
    else:
        print(f"[extract] LLM backend: {llm.backend()}")
        n_workers = _resolve_extract_workers(extract_workers)
        print(f"[extract] parallel extract: {n_workers} workers for {total} items")

        # Items missing 'id' can never be tracked by done_ids / _flush_locked
        # (both key on item["id"]) — filter them out up front and mark them
        # done as "malformed" now, rather than letting them reach
        # done_ids.add(item["id"]) or the _flush_locked() list comprehension
        # later, where a missing key would raise an uncaught KeyError.
        id_ok_work_slice = []
        for item in work_slice:
            if not item.get("id"):
                source_type = item.get("source", "unknown")
                source_stats.setdefault(source_type, {"gated": 0, "kept": 0, "skipped_confidence": 0})
                print(f"[extract] WARN malformed item (missing id), title={item.get('title')!r}, skipping")
                skipped += 1
                source_stats[source_type]["gated"] += 1
            else:
                id_ok_work_slice.append(item)
        work_slice = id_ok_work_slice

        def _process_item(item: dict) -> tuple[dict, str, str, dict | None]:
            """Runs in worker thread — gate + extract LLM calls only."""
            source_type = item.get("source", "unknown")
            title = item.get("title")
            abstract = item.get("abstract")
            if not item.get("id") or not title or not isinstance(abstract, str):
                # Permanently malformed item (missing/None id, title, or
                # abstract) — skip-and-continue like "gated"/"unparsable"
                # rather than raising, which would trip the full-batch abort
                # path and deterministically re-wedge on every rerun. A
                # missing 'id' in particular must be caught here rather than
                # downstream in done_ids.add(item["id"]) / _flush_locked(),
                # both of which assume every item has an "id".
                return item, source_type, "malformed", None
            gate_prompt = _gate_prompt(source_type, tax_text, item)
            gate = llm.ask_role("gate", gate_prompt, 5)
            if not gate.upper().startswith("Y"):
                return item, source_type, "gated", None
            raw = llm.ask_role("extract",
                          EXTRACT_PROMPT.format(taxonomy=tax_text, fields=", ".join(tax["fields"]),
                                                title=title, abstract=abstract[:3000]))
            raw = re.sub(r"^```(json)?|```$", "", raw, flags=re.M).strip()
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                return item, source_type, "unparsable", None
            if not isinstance(rec, dict):
                # Valid JSON but not an object (e.g. a bare list/string/number/
                # null) — treat the same as unparsable so the aggregation
                # loop's rec.get()/rec.update() calls never see a non-dict.
                return item, source_type, "unparsable", None
            return item, source_type, "ok", rec

        done_ids: set = set()
        lock = threading.Lock()

        def _flush_locked() -> None:
            pend = [it for it in work_slice if it["id"] not in done_ids]
            _atomic_write_json(CAPS_OUT, out)
            _atomic_write_json(INBOX, pend + rest_after_work)

        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            futures = {pool.submit(_process_item, item): item for item in work_slice}
            for fut in as_completed(futures):
                item = futures[fut]
                source_type = item.get("source", "unknown")
                try:
                    _, _, status, rec = fut.result()
                except Exception as e:
                    pool.shutdown(wait=False, cancel_futures=True)
                    with lock:
                        _flush_locked()
                    done = len(done_ids)
                    print(f"[extract] ABORT after {done}/{total} processed: {e}")
                    print(f"[extract] progress saved — kept {kept}, {total - done} items remain in inbox; rerun to resume")
                    raise SystemExit(1)

                with lock:
                    source_stats.setdefault(source_type, {"gated": 0, "kept": 0, "skipped_confidence": 0})
                    kept_this = False
                    if status == "gated":
                        skipped += 1
                        source_stats[source_type]["gated"] += 1
                    elif status == "unparsable":
                        print(f"[extract] WARN unparsable JSON for {item['id']}, skipping")
                        skipped += 1
                        source_stats[source_type]["gated"] += 1
                    elif status == "malformed":
                        print(f"[extract] WARN malformed item (missing title/abstract) for {item.get('id')}, skipping")
                        skipped += 1
                        source_stats[source_type]["gated"] += 1
                    elif min_confidence > 0.0 and _coerce_confidence(rec.get("confidence", 0)) < min_confidence:
                        low_confidence += 1
                        source_stats[source_type]["skipped_confidence"] += 1
                    else:
                        rec.update({"source_id": item["id"], "source_url": item.get("url", ""),
                                    "source_title": item["title"], "published": item.get("published", ""),
                                    "source": source_type})
                        out.append(rec)
                        kept += 1
                        source_stats[source_type]["kept"] += 1
                        kept_this = True
                    done_ids.add(item["id"])
                    if kept_this:
                        print(f"[extract] {len(done_ids)}/{total} kept: {rec.get('capability', '')[:80]}")
                    _flush_locked()

    mode = "heuristic" if dry_run else "LLM"
    print(f"[extract] ({mode}) kept {kept}, gated out {skipped}, low-confidence skipped {low_confidence} -> {CAPS_OUT.name} ({len(out)} total)")
    if source_stats:
        print("[extract] source gate rates:")
        for src, stats in sorted(source_stats.items()):
            gated = stats["gated"]
            kept_s = stats["kept"]
            conf_skip = stats.get("skipped_confidence", 0)
            total_src = gated + kept_s + conf_skip
            pct = f"{kept_s}/{total_src} kept ({kept_s * 100 // total_src}%)" if total_src else "0 items"
            print(f"[extract]   {src}: {pct}")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="keyword heuristic, no API calls")
    p.add_argument("--limit", type=int, default=None, help="process at most N inbox items")
    p.add_argument("--min-confidence", type=float, default=0.0, help="skip capabilities below confidence threshold (0.0-1.0)")
    p.add_argument("--extract-workers", type=int, default=None,
                   help="parallel gate/extract LLM workers (default THREADLINE_EXTRACT_WORKERS or 5)")
    a = p.parse_args()
    run(a.dry_run, a.limit, a.min_confidence, a.extract_workers)
