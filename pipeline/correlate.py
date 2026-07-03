"""
correlate.py — Stage 3+4: match capabilities to stalled-project blockers,
emit signals, and update revival scores.

Matching logic (v0):
  - Each case carries blockerType (label); taxonomy maps labels <-> ids.
  - A capability matches a case when their blocker classes intersect.
  - Same-field AND cross-field matches both count; cross-field matches are
    flagged (they're ThreadLine's signature insight).
  - delta = round(maturity * confidence), capped at +5 per signal.
  - Optional --judge re-scores each match 0-1 with claude-sonnet-4-6
    before accepting (uses ANTHROPIC_API_KEY SDK or `claude` CLI — see pipeline/llm.py).

Usage:
    python -m pipeline.correlate            # heuristic accept
    python -m pipeline.correlate --judge    # LLM-judged relevance
"""
from __future__ import annotations

import argparse
import difflib
import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import embeddings, llm
from .signals import build_pipeline_signal

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CAPS_IN = DATA / "extracted_capabilities.json"
CASES = DATA / "cases.json"
SIGNALS = DATA / "signals.json"
PROCESSED = DATA / "processed_capabilities.json"

# Cosine-similarity threshold for the semantic recall path (Phase 3).
# Tunable via THREADLINE_SEMANTIC_TAU; tuned against the golden eval set via
# scripts/sweep_thresholds.py. 0.45 + judge threshold 0.40 gave P=1.00 R=0.94
# F1=0.97 (vs 0.72/0.50 baseline P=1.00 R=0.50). Low tau widens the candidate
# net (more judge calls); the judge is the precision guard. Raise tau to ~0.55
# to cut judge-call volume at the cost of a few cross-field recalls.
def _semantic_tau() -> float:
    try:
        return float(os.environ.get("THREADLINE_SEMANTIC_TAU", "0.45"))
    except (ValueError, TypeError):
        return 0.45


SEMANTIC_TAU = _semantic_tau()

# Per-case cap on emitted signals after dedupe (Phase 4).
# Tunable via THREADLINE_TOPN_PER_CASE; clamped to >= 1.
DEDUPE_RATIO = 0.82  # same threshold as ingest_cases._is_dup


def _topn_per_case() -> int:
    try:
        n = int(os.environ.get("THREADLINE_TOPN_PER_CASE", "3"))
    except ValueError:
        n = 3
    return max(1, n)


def _resolve_judge_workers(workers: int | None) -> int:
    """Parallel judge LLM workers (I/O-bound; default 5, max 32)."""
    if workers is not None:
        n = int(workers)
    else:
        try:
            n = int(os.environ.get("THREADLINE_JUDGE_WORKERS", "5"))
        except ValueError:
            n = 5
    return max(1, min(n, 32))


def _norm(s: str) -> str:
    """Normalize text for fuzzy comparison (mirrors ingest_cases._norm)."""
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()

JUDGE_MODEL = "claude-sonnet-4-6"
JUDGE_PROMPT = """Stalled project: {title}
What happened: {then}
Why it stalled: {blocker}
Where it stands now: {now}
Field: {from_field}

New capability (from {field}): {capability}
Source: {source_title}

How directly could this new capability help dissolve that specific blocker?
Consider technical fit, not hype.

Reply with ONLY a JSON object, no prose, no markdown fences, in this exact
shape:
{{"score": <float 0.0-1.0>, "rationale": "<one short sentence on why or why not>", "mechanism": "<one sentence: how this capability dissolves the blocker>"}}"""


def _label_to_ids(tax: dict) -> dict[str, list[str]]:
    """case blockerType label -> taxonomy ids (a label may map to one id).

    Registers, for each class, the exact label plus normalized forms of both
    the label and the dotted id. Bulk-injected cases use label variants
    ("Manufacturing precision" vs canonical "Manufacturing precision & scale",
    "Regulation & trust" vs "Regulation & public trust", "Forecasting
    uncertainty", "Extraction cost"). Normalizing the dotted id
    (manufacturing.precision -> "manufacturing precision") recovers those
    variants without a hand-maintained alias table, so they are no longer
    silently dropped from correlation. Lookup uses _case_class_ids().
    """
    m: dict[str, list[str]] = {}
    for bid, meta in tax["blocker_classes"].items():
        for key in (meta["label"], _norm(meta["label"]), _norm(bid)):
            ids = m.setdefault(key, [])
            if bid not in ids:
                ids.append(bid)
    return m


def _case_class_ids(case: dict, label_map: dict) -> list[str]:
    """Resolve a case's blockerType to taxonomy ids, tolerant of label variants.

    Tries the raw blockerType first (exact match, preserves prior behavior),
    then falls back to its normalized form so reworded labels still resolve.
    """
    bt = case.get("blockerType", "")
    return label_map.get(bt) or label_map.get(_norm(bt), [])


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _safe_blocker_classes(raw: object, cap: dict | None = None) -> set:
    """Sanitize a capability's raw ``blocker_classes`` into a hashable set of
    strings, never raising.

    extract.py only validates ``isinstance(rec, dict)`` before writing a
    capability record, so ``blocker_classes`` can arrive as a bare string
    (which ``set()`` would silently shred into individual characters), a
    list containing unhashable elements like nested lists (which ``set()``
    would raise TypeError on), or anything else. Both malformed shapes must
    degrade to an empty set (taxonomy recall disabled for that capability)
    with a visible warning, rather than crashing the caller or silently
    corrupting matches. Shared by correlate.run()'s Pass 1 and
    eval_matcher.predict() so neither can silently diverge from the other.
    """
    cap = cap or {}
    if isinstance(raw, list):
        try:
            return set(raw)
        except TypeError:
            print(f"[correlate] WARN capability {cap.get('capability', '')!r} has "
                  f"unhashable blocker_classes elements ({raw!r}); taxonomy "
                  f"recall disabled for it")
            return set()
    print(f"[correlate] WARN capability {cap.get('capability', '')!r} has "
          f"non-list blocker_classes ({raw!r}); taxonomy recall disabled "
          f"for it")
    return set()


def _is_wellformed_blocker_classes(raw: object) -> bool:
    """True iff raw is a list of plain strings (the shape build_pipeline_signal
    expects). Anything else (bare string, list of lists, dict, etc.) would
    corrupt signals.py's `list(cap.get("blocker_classes") or [])` -- e.g. a
    bare non-empty string is truthy so `or []` doesn't trigger, and
    `list("foo")` shreds it into individual characters."""
    return isinstance(raw, list) and all(isinstance(x, str) for x in raw)


def _safe_num(val: object, default):
    """Coerce val to a finite float; return `default` unchanged on any
    failure (non-numeric, None, or non-finite like nan/inf). Never raises.
    Shared by the delta-accumulation and status-derivation case["score"]/
    case["impactScore"] reads, both of which can otherwise crash the whole
    correlate.run() batch on a hand-edited (per CLAUDE.md) non-numeric score.
    """
    try:
        f = float(val)
        if not math.isfinite(f):
            raise ValueError
        return f
    except (TypeError, ValueError):
        return default


def _cap_numeric(cap: dict, key: str, default: float) -> float:
    """cap.get(key, default), coerced to float and tolerant of bad LLM output.

    extract.py only validates ``isinstance(rec, dict)`` before writing a
    capability record; it never checks that 'maturity'/'confidence' are
    present and numeric. ``cap.get(key, default)`` only substitutes the
    default when the KEY IS ABSENT — a present-but-null or non-numeric value
    (e.g. "confidence": null or "maturity": "high") passes straight through
    and later arithmetic/comparisons raise TypeError, aborting the whole
    correlate.run() batch. Warn (mirroring the non-list blocker_classes
    warning) and default instead of crashing.
    """
    if key not in cap:
        return float(default)
    raw = cap[key]
    try:
        if raw is None:
            raise TypeError
        val = float(raw)
        if not math.isfinite(val):
            raise ValueError
        return val
    except (TypeError, ValueError):
        print(f"[correlate] WARN capability {cap.get('capability', '')!r} has "
              f"non-numeric {key} ({raw!r}); defaulting to {default}")
        return float(default)


def _parse_judge_reply(txt: str) -> dict:
    """Defensively parse the judge LLM reply into {score, rationale, mechanism}.

    Tries, in order:
      1. json.loads on the whole reply.
      2. Brace-scan to extract the first balanced {...} object and json.loads it.
      3. A bare float anywhere in the text -> score only.
      4. Fallback: {"score": 0.0, "rationale": "", "mechanism": ""}.

    Never raises.
    """
    fallback = {"score": 0.0, "rationale": "", "mechanism": ""}
    txt = (txt or "").strip()
    if not txt:
        return fallback

    def _normalize(obj: dict) -> dict:
        score = obj.get("score", 0.0)
        try:
            score = _clamp01(float(score))
        except (TypeError, ValueError):
            score = 0.0
        rationale = obj.get("rationale", "")
        mechanism = obj.get("mechanism", "")
        return {
            "score": score,
            "rationale": str(rationale) if rationale is not None else "",
            "mechanism": str(mechanism) if mechanism is not None else "",
        }

    # 1. Clean JSON
    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            return _normalize(obj)
    except (json.JSONDecodeError, ValueError):
        pass

    # 2. Try each successive "{" as the start of a JSON object, using the
    # real JSON decoder (json.JSONDecoder().raw_decode) to locate the end of
    # the object. A manual brace-counting scan is NOT string/escape-aware:
    # a literal '{' or '}' inside a JSON string value (e.g. a rationale like
    # "Uses { partial brace...") is perfectly legal JSON but throws off a
    # naive depth counter, causing the real object to never be found.
    # raw_decode() parses JSON syntax properly (respecting quoted strings),
    # so it correctly locates the object regardless of what braces appear
    # inside string values.
    decoder = json.JSONDecoder()
    start = txt.find("{")
    while start != -1:
        try:
            obj, _end = decoder.raw_decode(txt, start)
            if isinstance(obj, dict):
                return _normalize(obj)
        except ValueError:
            pass
        start = txt.find("{", start + 1)

    # 3. A bare probability-shaped token anywhere in the text (only 0, 0.x,
    # or 1(.0*) — NOT an arbitrary number). Judge replies that refuse/fail
    # to produce JSON often still contain unrelated numbers (a publication
    # year, a section number, etc.); blindly grabbing the first digit
    # sequence and clamping it into [0,1] can spike an unrelated number
    # (e.g. "2024") up to a max-confidence 1.0 score. A parse failure should
    # degrade conservatively, not spike to maximum confidence.
    m = re.search(r"\b(?:0(?:\.\d+)?|1(?:\.0+)?)\b", txt)
    if m:
        try:
            return {"score": _clamp01(float(m.group(0))), "rationale": "", "mechanism": ""}
        except ValueError:
            pass

    # 4. Give up gracefully
    return fallback


def _judge(case: dict, cap: dict) -> dict:
    """Ask the judge LLM to score relevance with rationale + mechanism.

    Returns {"score": float in [0,1], "rationale": str, "mechanism": str}.
    Never raises — defensive parsing handles malformed replies.
    """
    try:
        txt = llm.ask_role("judge", JUDGE_PROMPT.format(
            title=case["title"], then=case.get("then", ""),
            blocker=case["blocker"], now=case.get("now", ""),
            from_field=case.get("from", ""),
            field=cap["field"], capability=cap["capability"],
            source_title=cap.get("source_title", "")), 200)
    except Exception:  # noqa: BLE001 — _judge must never raise
        return {"score": 0.0, "rationale": "", "mechanism": ""}
    return _parse_judge_reply(txt)


def _normalize_case(case: dict) -> dict:
    """Reconcile the two case schemas in place, filling missing fields only.

    Curated cases carry from/blocker/then/now; bulk-injected cases carry
    field/why_stalled/unlock instead. correlate (cross-field detection, the
    judge prompt, embedding text) reads the curated keys, so without this shim
    ~9k bulk cases present from=None (every match falsely flagged cross-field)
    and an empty blocker (the judge sees nothing). Mirrors the site's
    normalizeCase(). Only fills blanks — never overwrites curated values.
    """
    if not case.get("from"):
        case["from"] = case.get("field") or case.get("from") or ""
    if not case.get("blocker"):
        case["blocker"] = case.get("why_stalled") or ""
    if not case.get("now"):
        case["now"] = case.get("unlock") or ""
    case.setdefault("then", "")
    return case


def _case_blocker_text(case: dict) -> str:
    """Text representation of a case's blocker, for embedding."""
    title = case.get("title", "")
    blocker = case.get("blocker", "")
    return f"{title} {blocker}".strip()


def _cap_text(cap: dict) -> str:
    """Text representation of a capability, for embedding."""
    capability = cap.get("capability", "")
    source_title = cap.get("source_title", "")
    return f"{capability} {source_title}".strip()


def _build_semantic_vectors(caps: list[dict], cases: list[dict]) -> tuple[dict, dict] | None:
    """Embed all case blocker texts and all capability texts.

    Returns (case_vecs, cap_vecs) keyed by case["id"] / id(cap), or None if
    embedding setup fails for any reason (embeddings.EmbeddingError or other
    exception) — callers should degrade to taxonomy-only on None.
    """
    try:
        case_texts = [_case_blocker_text(c) for c in cases]
        case_vectors = embeddings.embed(case_texts)
        cap_texts = [_cap_text(c) for c in caps]
        cap_vectors = embeddings.embed(cap_texts)
    except Exception as e:  # noqa: BLE001 — degrade gracefully, never crash the run
        print(f"[correlate] semantic recall disabled (embedding setup failed): {e}")
        return None

    case_vecs = {case["id"]: vec for case, vec in zip(cases, case_vectors)}
    cap_vecs = {id(cap): vec for cap, vec in zip(caps, cap_vectors)}
    return case_vecs, cap_vecs


def run(use_judge: bool, accept_threshold: float = 0.4, use_semantic: bool = False,
        judge_workers: int | None = None) -> None:
    tax = json.loads((ROOT / "taxonomy.json").read_text())
    caps = json.loads(CAPS_IN.read_text()) if CAPS_IN.exists() else []
    cases = json.loads(CASES.read_text())
    for _c in cases:
        _normalize_case(_c)
    signals = json.loads(SIGNALS.read_text()) if SIGNALS.exists() else []
    processed = json.loads(PROCESSED.read_text()) if PROCESSED.exists() else []
    label_map = _label_to_ids(tax)

    # Surface cases whose blockerType resolves to zero taxonomy ids (typo'd
    # or bespoke labels like "Technical barrier"). These can never taxonomy-
    # match any capability, so without --semantic they get no signal at all —
    # mirror the embedding-failure warning style so this stays visible
    # instead of silently dropping cases from correlation.
    # Precompute each case's taxonomy-id set once (depends only on the case
    # and the fixed label_map, not on any capability), reusing this same
    # full case-corpus walk instead of recomputing it once per capability
    # inside the Pass 1 loop below.
    unmapped: dict[str, int] = {}
    case_id_sets: dict[str, set] = {}
    for _c in cases:
        ids = set(_case_class_ids(_c, label_map))
        case_id_sets[_c["id"]] = ids
        if not ids:
            bt = _c.get("blockerType", "")
            unmapped[bt] = unmapped.get(bt, 0) + 1
    if unmapped:
        total_unmapped = sum(unmapped.values())
        labels = ", ".join(f"{bt!r} ({n})" for bt, n in sorted(unmapped.items()))
        print(f"[correlate] WARN {total_unmapped} case(s) have a blockerType with no "
              f"taxonomy match, taxonomy recall disabled for them: {labels}")

    if use_judge:
        print(f"[correlate] judge backend: {llm.backend()}")

    # Semantic recall (Phase 3): embed case blockers + capability texts up
    # front. Any failure (ollama down, no key, etc.) prints one warning and
    # falls back to taxonomy-only — never crashes the run.
    case_vecs: dict = {}
    cap_vecs: dict = {}
    if use_semantic and caps:
        vectors = _build_semantic_vectors(caps, cases)
        if vectors is None:
            use_semantic = False
        else:
            case_vecs, cap_vecs = vectors

    now = datetime.now(timezone.utc).strftime("%b %d").upper()
    new_signals = 0
    topn = _topn_per_case()

    # Accepted candidates grouped by case id, collected across all caps.
    # Each entry carries everything needed to build a signal later.
    by_case: dict[str, list[dict]] = {}

    # Pass 1 (gate, no LLM): collect every (cap, case) pair that clears the
    # taxonomy and/or semantic recall gate.
    pre_candidates: list[dict] = []
    cosine_mismatch_warned = False
    for cap in caps:
        raw_bc = cap.get("blocker_classes", [])
        cap_classes = _safe_blocker_classes(raw_bc, cap)
        cap_vec = cap_vecs.get(id(cap))
        for case in cases:
            case_ids = case_id_sets[case["id"]]
            taxonomy_match = bool(cap_classes & case_ids)

            semantic_match = False
            similarity = 0.0
            if use_semantic:
                case_vec = case_vecs.get(case["id"])
                if cap_vec is not None and case_vec is not None:
                    try:
                        similarity = embeddings.cosine(cap_vec, case_vec)
                        semantic_match = similarity >= SEMANTIC_TAU
                    except ValueError as e:
                        # Mismatched vector dimensions (corrupted cache entry,
                        # embedding model changed mid-run, inconsistent custom
                        # endpoint, etc). Degrade this single pair to
                        # taxonomy-only rather than aborting the entire batch.
                        if not cosine_mismatch_warned:
                            print(f"[correlate] WARN embedding dimension "
                                  f"mismatch during semantic recall ({e}); "
                                  f"degrading affected pairs to taxonomy-only")
                            cosine_mismatch_warned = True
                        similarity = 0.0
                        semantic_match = False

            if not (taxonomy_match or semantic_match):
                continue

            if taxonomy_match and semantic_match:
                match_source = "both"
            elif taxonomy_match:
                match_source = "taxonomy"
            else:
                match_source = "semantic"

            pre_candidates.append({
                "cap": cap,
                "case": case,
                "case_ids": case_ids,
                "cap_classes": cap_classes,
                "match_source": match_source,
                "similarity": similarity,
            })

        processed.append(cap)

    # Pass 2 (judge, LLM): each (cap, case) pair is judged independently, so
    # fan them out across a thread pool — same pattern as ingest_cases'
    # seed-extract workers. Order is preserved via map().
    if use_judge and pre_candidates:
        n_workers = _resolve_judge_workers(judge_workers)
        print(f"[correlate] judge: {n_workers} workers for {len(pre_candidates)} candidate pairs")
        with ThreadPoolExecutor(max_workers=n_workers) as pool:
            judge_results = list(pool.map(
                lambda pc: _judge(pc["case"], pc["cap"]), pre_candidates))
        for pc, judge_result in zip(pre_candidates, judge_results):
            pc["judge_result"] = judge_result

    # Pass 3 (build, no LLM): score, threshold, and group into by_case.
    for pc in pre_candidates:
        cap = pc["cap"]
        case = pc["case"]
        case_ids = pc["case_ids"]
        match_source = pc["match_source"]

        # Relevance scoring:
        #  - judge mode: judge_score is the only relevance number for ALL
        #    candidates (taxonomy, semantic, or both) — embeddings widen
        #    recall, the judge guards precision.
        #  - non-judge taxonomy/both candidates: keep the existing
        #    heuristic, extraction confidence as relevance.
        #  - non-judge semantic-only candidates: there is no taxonomy
        #    agreement and no judge to vouch for them, so use the cosine
        #    similarity itself as relevance rather than handing out a
        #    free `confidence` (~0.5) pass.
        rationale = None
        mechanism = ""
        if use_judge:
            judge_result = pc["judge_result"]
            relevance = judge_result["score"]
            rationale = judge_result["rationale"]
            mechanism = judge_result["mechanism"]
        elif match_source == "semantic":
            relevance = pc["similarity"]
        else:
            relevance = _cap_numeric(cap, "confidence", 0.5)

        if relevance < accept_threshold:
            continue

        maturity = _cap_numeric(cap, "maturity", 2)
        delta = max(1, min(5, round(maturity * relevance)))
        cap_field = cap.get("field", "")
        cap_capability = cap.get("capability", "")
        cross = cap_field != case["from"]
        headline = (f"{cap_capability}"
                    f"{' (cross-field: ' + cap_field + ')' if cross else ''}")
        judge_score = relevance if use_judge else None
        score = judge_score if use_judge else relevance

        by_case.setdefault(case["id"], []).append({
            "cap": cap,
            "case": case,
            "case_class_ids": list(case_ids),
            "cap_classes": pc["cap_classes"],
            "score": score,
            "delta": delta,
            "match_source": match_source,
            "headline": headline,
            "rationale": rationale,
            "mechanism": mechanism,
            "judge_score": judge_score,
            "cross": cross,
        })

    # Per-case: sort by score desc, dedupe near-identical capability
    # headlines, then keep only the top-N.
    for case_id, candidates in by_case.items():
        candidates.sort(key=lambda c: c["score"], reverse=True)

        kept: list[dict] = []
        kept_norms: list[str] = []
        dropped_dup = 0
        for cand in candidates:
            if len(kept) >= topn:
                break
            norm = _norm(cand["cap"].get("capability", ""))
            # Blank/missing capability text normalizes to "", and
            # SequenceMatcher(None, "", "").ratio() == 1.0, so without the
            # `bool(norm)` guard any two capabilities that both lack
            # capability text would be treated as near-identical duplicates
            # of each other even though they share nothing but a missing
            # field. Only compare against kept_norms when there's actual
            # text to compare.
            is_dup = bool(norm) and any(
                difflib.SequenceMatcher(None, norm, k).ratio() >= DEDUPE_RATIO
                for k in kept_norms
            )
            if is_dup:
                dropped_dup += 1
                continue
            kept.append(cand)
            kept_norms.append(norm)

        dropped_topn = max(0, len(candidates) - len(kept) - dropped_dup)

        for cand in kept:
            cap = cand["cap"]
            case = cand["case"]
            # If the capability's raw blocker_classes isn't a well-formed
            # list of strings, build_pipeline_signal must not see the raw
            # field (see _is_wellformed_blocker_classes docstring) -- pass a
            # shallow copy with the already-sanitized cap_classes instead so
            # the emitted signal's taxonomy.capability_classes stays sane.
            if not _is_wellformed_blocker_classes(cap.get("blocker_classes")):
                cap = dict(cap)
                cap["blocker_classes"] = list(cand["cap_classes"])
            signals.append(build_pipeline_signal(
                date=now,
                cap=cap,
                case=case,
                case_class_ids=cand["case_class_ids"],
                tax=tax,
                delta=cand["delta"],
                headline=cand["headline"],
                judge_score=cand["judge_score"],
                rationale=cand["rationale"],
                mechanism=cand["mechanism"],
                match_source=cand["match_source"],
            ))
            case["score"] = min(100, _safe_num(case.get("score", 50), 50) + cand["delta"])
            new_signals += 1
            tag = "CROSS" if cand["cross"] else "same "
            print(f"[correlate] [{tag}] {cap.get('field', ''):>17} -> {case['title']}: "
                  f"+{cand['delta']} ({cand['match_source']})")

        if dropped_dup or dropped_topn:
            print(f"[correlate]   {case_id}: kept {len(kept)}, "
                  f"dropped {dropped_dup} near-dup, {dropped_topn} over top-{topn}")

    # Derive status from final revival score (overrides ingest default of "stalled").
    # Unify the curated `score` and mined `impactScore` so neither schema is ignored.
    # Cases with no matched capability are left for pipeline.derive_status (Stage 4.5),
    # which scores the bulk seed corpus that never reaches correlate.
    for case in cases:
        raw_s = case.get("score")
        if raw_s is None:
            raw_s = case.get("impactScore", 0)
        s = _safe_num(raw_s, None)
        if s is None:
            print(f"[correlate] WARN case {case.get('id', '')!r} has non-numeric "
                  f"score/impactScore ({raw_s!r}); defaulting to 0")
            s = 0.0
        case["status"] = "revived" if s >= 80 else "motion" if s >= 50 else "watch" if s >= 25 else "stalled"

    CASES.write_text(json.dumps(cases, indent=1))
    SIGNALS.write_text(json.dumps(signals, indent=1))
    PROCESSED.write_text(json.dumps(processed, indent=1))
    CAPS_IN.write_text(json.dumps([], indent=1))
    print(f"[correlate] emitted {new_signals} signals; scores updated; "
          f"{len(processed)} capabilities archived")

    # Sync to SQLite (non-fatal if DB not initialized yet)
    try:
        from .db import conn_ctx, init_db, upsert_case, upsert_signal
        init_db()
        with conn_ctx() as conn:
            for case in cases:
                upsert_case(conn, case)
            # Sync only the newly emitted signals (last new_signals entries)
            for sig in signals[-new_signals:] if new_signals else []:
                paper_id = None
                srcs = sig.get("sources", [])
                if srcs:
                    paper_id = srcs[0].get("arxiv_id") or srcs[0].get("url") or None
                upsert_signal(conn, sig, paper_id=paper_id)
        if new_signals:
            print(f"[correlate] synced {new_signals} signals → SQLite")
    except Exception as _e:
        print(f"[correlate] WARN SQLite sync failed (non-fatal): {_e}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--judge", action="store_true", help="LLM relevance judging before accept")
    p.add_argument("--threshold", type=float, default=0.4)
    p.add_argument("--semantic", action="store_true",
                    help="enable embedding-based semantic recall (Phase 3); "
                         "degrades to taxonomy-only if the embedding provider fails")
    p.add_argument("--judge-workers", type=int, default=None,
                   help="parallel judge LLM workers (default THREADLINE_JUDGE_WORKERS or 5)")
    a = p.parse_args()
    run(a.judge, a.threshold, a.semantic, a.judge_workers)
