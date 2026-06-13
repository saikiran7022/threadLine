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
import re
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INBOX = DATA / "inbox.json"
CAPS_OUT = DATA / "extracted_capabilities.json"

# Model selection now lives in llm.py role chains ("gate", "extract"); override
# via pipeline/llm_config.json or THREADLINE_GATE / THREADLINE_EXTRACT env vars.
# These constants are the documented defaults only.
GATE_MODEL = "claude-haiku-4-5"
EXTRACT_MODEL = "claude-sonnet-4-6"

GATE_PROMPT = """You are a triage classifier for ThreadLine, a system that matches new
technical capabilities to blockers of stalled science/engineering projects.

Blocker taxonomy (id: description):
{taxonomy}

Paper title: {title}
Abstract: {abstract}

Question: does this paper plausibly ADVANCE a capability relevant to ANY blocker
class above? Reply with exactly one word: YES or NO."""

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


def run(dry_run: bool, limit: int | None = None) -> list[dict]:
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    # Full snapshot so --dry-run never mutates the real harvest queue on disk.
    inbox_full = json.loads(INBOX.read_text()) if INBOX.exists() else []
    out = json.loads(CAPS_OUT.read_text()) if CAPS_OUT.exists() else []
    if limit:
        work_slice, rest_after_work = inbox_full[:limit], inbox_full[limit:]
    else:
        work_slice, rest_after_work = inbox_full, []

    if not dry_run:
        print(f"[extract] LLM backend: {llm.backend()}")
    tax_text = _taxonomy_text(tax)
    kept = skipped = 0
    pending = list(work_slice)
    total = len(pending)

    def _flush(pend: list[dict]) -> None:
        CAPS_OUT.write_text(json.dumps(out, indent=1))
        if dry_run:
            INBOX.write_text(json.dumps(inbox_full, indent=1))
        else:
            INBOX.write_text(json.dumps(pend + rest_after_work, indent=1))

    while pending:
        item = pending[0]
        if dry_run:
            rec = _heuristic_extract(item, tax)
            if rec is None:
                skipped += 1
                pending.pop(0)
                continue
        else:
            try:
                gate = llm.ask_role("gate",
                               GATE_PROMPT.format(taxonomy=tax_text, title=item["title"],
                                                  abstract=item["abstract"][:2000]), 5)
                if not gate.upper().startswith("Y"):
                    skipped += 1
                    pending.pop(0)
                    _flush(pending)
                    continue
                raw = llm.ask_role("extract",
                              EXTRACT_PROMPT.format(taxonomy=tax_text, fields=", ".join(tax["fields"]),
                                                    title=item["title"], abstract=item["abstract"][:3000]))
            except Exception as e:
                # Persist queue; failed item stays at front for retry.
                _flush(pending)
                done = total - len(pending)
                print(f"[extract] ABORT after {done}/{total} processed: {e}")
                print(f"[extract] progress saved — kept {kept}, {len(pending)} items remain in inbox; rerun to resume")
                raise SystemExit(1)
            raw = re.sub(r"^```(json)?|```$", "", raw, flags=re.M).strip()
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                print(f"[extract] WARN unparsable JSON for {item['id']}, skipping")
                skipped += 1
                pending.pop(0)
                _flush(pending)
                continue

        rec.update({"source_id": item["id"], "source_url": item.get("url", ""),
                    "source_title": item["title"], "published": item.get("published", "")})
        out.append(rec)
        kept += 1
        pending.pop(0)
        if not dry_run:
            done = total - len(pending)
            print(f"[extract] {done}/{total} kept: {rec.get('capability', '')[:80]}")
            _flush(pending)

    _flush(pending)
    mode = "heuristic" if dry_run else "LLM"
    print(f"[extract] ({mode}) kept {kept}, gated out {skipped} -> {CAPS_OUT.name} ({len(out)} total)")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="keyword heuristic, no API calls")
    p.add_argument("--limit", type=int, default=None, help="process at most N inbox items")
    a = p.parse_args()
    run(a.dry_run, a.limit)
