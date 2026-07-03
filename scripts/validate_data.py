#!/usr/bin/env python3
"""validate_data.py — read-only data-integrity checker for ThreadLine.

Loads taxonomy.json plus every data/*.json file (each loaded at most once —
data/cases.json is ~20MB / 11k records) and runs a battery of consistency
checks. Prints a summary count per check category and exits non-zero if any
*hard* violation is found. Known/tolerated label variants that correlate.py
already normalizes (see pipeline/correlate.py _label_to_ids()/_norm()) are
reported as informational, not failures.

Read-only: this script never writes to data/ or taxonomy.json. It is a
checker, not a fixer.

Usage:
    python3 scripts/validate_data.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

VALID_STATUSES = {"stalled", "watch", "motion", "revived"}
URL_RE = re.compile(r"^https?://\S+$")

# Mirrors pipeline/correlate.py run()'s default accept_threshold. Any
# "pipeline"-provenance signal persisted below this bar means the source
# data was written by a run that bypassed (or predates) the accept-threshold
# gate in correlate.py — i.e. the pipeline's own relevance filter, not a
# policy call this script is re-litigating.
DEFAULT_ACCEPT_THRESHOLD = 0.4


def _norm(s: str) -> str:
    """Normalize text for fuzzy comparison (mirrors pipeline/correlate.py _norm)."""
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _load(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _resolve_seed_blocker(raw: str, blocker_labels: dict) -> tuple[str, str, bool]:
    """Re-implements scripts/seed_to_cases.py's resolve_blocker() (exact-id,
    exact-label, then partial-label match against `raw`), but also reports
    whether a real match was found. Returns (key, label, matched) where
    `matched` is False only when resolve_blocker() would have silently
    fallen through to its 'manufacturing.precision' default because none of
    the exact-id / exact-label / partial-match branches fired — i.e. exactly
    the case seed_to_cases.py itself gives no warning for.
    """
    if raw in blocker_labels:
        return raw, blocker_labels[raw], True
    for k, lbl in blocker_labels.items():
        if lbl.lower() == raw.lower():
            return k, lbl, True
    for k, lbl in blocker_labels.items():
        if k in raw.lower() or raw.lower() in lbl.lower():
            return k, lbl, True
    return "manufacturing.precision", blocker_labels["manufacturing.precision"], False


def _blocker_label_map(tax: dict) -> dict:
    """blockerType -> resolvable, mirroring correlate.py's _label_to_ids()."""
    m: dict[str, list[str]] = {}
    for bid, meta in tax["blocker_classes"].items():
        for key in (meta["label"], _norm(meta["label"]), _norm(bid)):
            ids = m.setdefault(key, [])
            if bid not in ids:
                ids.append(bid)
    return m


def main() -> int:
    hard_failures = 0
    warnings = 0

    tax = _load(ROOT / "taxonomy.json")
    fields = set(tax["fields"])
    blocker_ids = set(tax["blocker_classes"].keys())
    blocker_label_map = _blocker_label_map(tax)

    print("=== taxonomy.json ===")
    print(f"  fields: {len(fields)}  blocker_classes: {len(blocker_ids)}")

    # --- data/cases.json --------------------------------------------------
    cases_path = DATA / "cases.json"
    cases = _load(cases_path)
    print(f"\n=== data/cases.json ({len(cases)} records) ===")

    required_keys = ("id", "title", "status", "score", "blockerType", "unlocks")
    ids_seen: dict[str, int] = {}
    titles_seen: dict[str, int] = {}
    missing_required = []
    missing_from_or_field = []
    bad_status = []
    bad_from_field = []
    bad_unlocks = []
    unresolved_blocker_types = []
    truncated_unlock = []
    bad_confidence = []
    bad_score = []
    bad_diff_rows = []
    bad_impact_rows = []
    case_ids: set[str] = set()

    for c in cases:
        cid = c.get("id")
        case_ids.add(cid)
        ids_seen[cid] = ids_seen.get(cid, 0) + 1
        title = c.get("title")
        if title is not None:
            titles_seen[title] = titles_seen.get(title, 0) + 1

        missing = [k for k in required_keys if k not in c]
        if missing:
            missing_required.append((cid, missing))

        if "from" not in c and "field" not in c:
            missing_from_or_field.append(cid)

        status = c.get("status")
        if status not in VALID_STATUSES:
            bad_status.append((cid, status))

        ff = c.get("from") or c.get("field")
        if ff is not None and ff not in fields:
            bad_from_field.append((cid, ff))

        for u in c.get("unlocks", []) or []:
            if u not in fields:
                bad_unlocks.append((cid, u))

        bt = c.get("blockerType", "")
        if bt not in blocker_label_map and _norm(bt) not in blocker_label_map:
            unresolved_blocker_types.append((cid, bt))

        if "confidence" in c:
            conf = c.get("confidence")
            if not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0 <= conf <= 1):
                bad_confidence.append((cid, conf))

        # site/index.html clamps case.score to 0-100 via
        # `Math.max(0, Math.min(100, _rawScore))`, confirming 0-100 is the
        # intended range -- a score outside that range currently passes
        # validation silently and gets silently clamped by the front-end
        # with no data-quality signal anywhere.
        if "score" in c:
            score = c.get("score")
            if not isinstance(score, (int, float)) or isinstance(score, bool) or not (0 <= score <= 100):
                bad_score.append((cid, score))

        for row in c.get("diff", []) or []:
            if not (isinstance(row, list) and len(row) == 3):
                bad_diff_rows.append((cid, row))

        for row in c.get("impact", []) or []:
            if not (isinstance(row, list) and len(row) == 2):
                bad_impact_rows.append((cid, row))

        # Detect hard mid-word truncation of the "<template>: <detail>" form
        # of `unlock` used by the mined "field"/"why_stalled" case schema
        # (seen previously when a fixed-width slice of `why_stalled` was
        # appended without regard to word boundaries, e.g. "...drop below ."
        # or "...causing undetecte."). Scoped to that schema specifically
        # (rather than every case's `unlock`) to avoid false positives on
        # the older then/now/blocker schema, where a bare ":" is often just
        # prose punctuation or notation (e.g. "H:C ratio").
        unlock_text = c.get("unlock") or ""
        if "field" in c and "why_stalled" in c and ":" in unlock_text:
            detail = unlock_text.split(":", 1)[1].strip()
            if detail and (
                re.search(r"\s\.$", unlock_text)
                or detail[-1] not in ".!?%\")'"
            ):
                truncated_unlock.append((cid, unlock_text))

    # Detect the "id-suffix collision" duplicate class: scripts/_id_utils.py's
    # unique_suffix() (used by seed_to_cases.py / gen_prog*.py /
    # merge_everyday_unlocks.py whenever two different name strings slugify
    # to the same base) silently coins a "-N" id instead of the generator's
    # own name-based dedup catching the collision. This has previously
    # produced confirmed true-duplicate pairs (e.g. desertec/desertec-2,
    # thorium-molten-salt-reactor/-2) but also has genuine false positives
    # (e.g. direct-air-capture-at/-2, quantum-error-correction-surface-code/
    # -50 are distinct cases that happen to share a slugified base), so this
    # is a low-noise informational WARN for manual review, not a hard
    # failure.
    suffix_re = re.compile(r"^(.+)-(\d+)$")
    suffix_collisions = []
    for cid in case_ids:
        m = suffix_re.match(cid or "")
        if m and m.group(1) in case_ids:
            suffix_collisions.append((m.group(1), cid))

    dup_ids = {k: v for k, v in ids_seen.items() if v > 1}
    dup_titles = {k: v for k, v in titles_seen.items() if v > 1}

    # Detect malformed id *shape* -- e.g. the slugify() trailing-hyphen
    # truncation bug (scripts/_id_utils.py: `slug[:maxlen]` with no re-strip
    # after the cut) that previously left 341 ids ending in '-' undetected
    # across multiple prior audit rounds. A well-formed id is a run of
    # lowercase-alnum segments joined by single hyphens -- this catches
    # trailing/leading/double hyphens and any other non-slug id shape.
    id_fmt_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
    bad_id_fmt = [cid for cid in case_ids if cid and not id_fmt_re.match(cid)]

    print(f"  duplicate ids: {len(dup_ids)}")
    if dup_ids:
        hard_failures += len(dup_ids)
        for k, v in list(dup_ids.items())[:10]:
            print(f"    FAIL duplicate id {k!r} x{v}")

    print(f"  duplicate titles: {len(dup_titles)}")
    if dup_titles:
        hard_failures += len(dup_titles)
        for k, v in list(dup_titles.items())[:10]:
            print(f"    FAIL duplicate title {k!r} x{v}")

    print(f"  malformed id shape (not lowercase-alnum-slug): {len(bad_id_fmt)}")
    if bad_id_fmt:
        hard_failures += len(bad_id_fmt)
        for cid in bad_id_fmt[:10]:
            print(f"    FAIL {cid!r} does not match ^[a-z0-9]+(-[a-z0-9]+)*$")

    print(f"  id-suffix collisions (possible dupes, manual review): {len(suffix_collisions)}")
    if suffix_collisions:
        warnings += len(suffix_collisions)
        for base, cid in suffix_collisions[:10]:
            print(f"    WARN {cid!r} shares base id {base!r} with an existing case — review for duplicate content")

    print(f"  records missing required keys: {len(missing_required)}")
    if missing_required:
        hard_failures += len(missing_required)
        for cid, missing in missing_required[:10]:
            print(f"    FAIL {cid!r} missing {missing}")

    print(f"  records missing from/field: {len(missing_from_or_field)}")
    if missing_from_or_field:
        hard_failures += len(missing_from_or_field)
        for cid in missing_from_or_field[:10]:
            print(f"    FAIL {cid!r} missing both from and field")

    print(f"  records with invalid status: {len(bad_status)}")
    if bad_status:
        hard_failures += len(bad_status)
        for cid, status in bad_status[:10]:
            print(f"    FAIL {cid!r} status={status!r}")

    print(f"  records with from/field not in taxonomy.fields: {len(bad_from_field)}")
    if bad_from_field:
        hard_failures += len(bad_from_field)
        for cid, ff in bad_from_field[:10]:
            print(f"    FAIL {cid!r} from/field={ff!r}")

    print(f"  unlocks entries not in taxonomy.fields: {len(bad_unlocks)}")
    if bad_unlocks:
        hard_failures += len(bad_unlocks)
        for cid, u in bad_unlocks[:10]:
            print(f"    FAIL {cid!r} unlocks contains {u!r}")

    print(f"  blockerType unresolved by taxonomy (exact or normalized): {len(unresolved_blocker_types)}")
    if unresolved_blocker_types:
        # Tolerated: correlate.py already resolves any label present in
        # blocker_label_map (which includes normalized dotted-id aliases).
        # Anything left here is a genuine gap, not a known alias.
        hard_failures += len(unresolved_blocker_types)
        for cid, bt in unresolved_blocker_types[:10]:
            print(f"    FAIL {cid!r} blockerType={bt!r} unresolved")

    print(f"  records with non-numeric/out-of-range confidence (0-1): {len(bad_confidence)}")
    if bad_confidence:
        hard_failures += len(bad_confidence)
        for cid, conf in bad_confidence[:10]:
            print(f"    FAIL {cid!r} confidence={conf!r}")

    print(f"  records with non-numeric/out-of-range score (0-100): {len(bad_score)}")
    if bad_score:
        hard_failures += len(bad_score)
        for cid, score in bad_score[:10]:
            print(f"    FAIL {cid!r} score={score!r}")

    print(f"  diff rows not a 3-element [dimension, before, after] list: {len(bad_diff_rows)}")
    if bad_diff_rows:
        hard_failures += len(bad_diff_rows)
        for cid, row in bad_diff_rows[:10]:
            print(f"    FAIL {cid!r} diff row={row!r}")

    print(f"  impact rows not a 2-element [stat, caption] list: {len(bad_impact_rows)}")
    if bad_impact_rows:
        hard_failures += len(bad_impact_rows)
        for cid, row in bad_impact_rows[:10]:
            print(f"    FAIL {cid!r} impact row={row!r}")

    print(f"  unlock text with likely mid-word truncation: {len(truncated_unlock)}")
    if truncated_unlock:
        # Informational: this is a content-quality smell, not a schema
        # violation, so it doesn't fail the run — but it's worth surfacing
        # since it has previously indicated real lost/garbled data (see
        # git history: fixed 129 cases where the colon-suffix detail was a
        # naive 100-char slice of `why_stalled` cut mid-word).
        warnings += len(truncated_unlock)
        for cid, text in truncated_unlock[:10]:
            print(f"    WARN {cid!r} unlock looks truncated: {text!r}")

    # --- data/signals.json --------------------------------------------------
    signals_path = DATA / "signals.json"
    if signals_path.exists():
        signals = _load(signals_path)
        print(f"\n=== data/signals.json ({len(signals)} records) ===")
        orphan_case_ids = []
        bad_urls = []
        sub_threshold = []
        bad_taxonomy_ids = []
        bad_delta = []
        bad_score_fields = []
        for s in signals:
            cid = s.get("caseId")
            if cid is not None and cid not in case_ids:
                orphan_case_ids.append((s, cid))
            for src in s.get("sources", []) or []:
                if not isinstance(src, dict):
                    bad_urls.append((cid, src))
                    continue
                url = src.get("url", "")
                if not URL_RE.match(url):
                    bad_urls.append((cid, url))
            scores = s.get("scores") or {}
            judge = scores.get("judge")
            if s.get("provenance") == "pipeline" and judge is not None \
                    and judge < DEFAULT_ACCEPT_THRESHOLD:
                sub_threshold.append((cid, judge, s.get("headline", "")))

            # pipeline/correlate.py's `_clamp01()` keeps both scores.judge and
            # scores.extraction_confidence within [0,1]; anything outside
            # that (or non-numeric) means the value bypassed the clamp.
            for score_key in ("judge", "extraction_confidence"):
                val = scores.get(score_key)
                if val is not None and (
                    not isinstance(val, (int, float)) or isinstance(val, bool)
                    or not (0 <= val <= 1)
                ):
                    bad_score_fields.append((cid, score_key, val))

            tax_sub = s.get("taxonomy") or {}
            for key in ("intersection_ids", "capability_classes", "case_classes"):
                for bid in tax_sub.get(key, []) or []:
                    if bid not in blocker_ids:
                        bad_taxonomy_ids.append((cid, key, bid))

            delta = s.get("delta")
            if delta is not None and (
                not isinstance(delta, (int, float)) or isinstance(delta, bool)
                or not (1 <= delta <= 5)
            ):
                bad_delta.append((cid, delta))
        print(f"  signals with caseId not in cases.json: {len(orphan_case_ids)}")
        if orphan_case_ids:
            hard_failures += len(orphan_case_ids)
            for _, cid in orphan_case_ids[:10]:
                print(f"    FAIL orphan caseId {cid!r}")
        print(f"  source urls failing pattern check: {len(bad_urls)}")
        if bad_urls:
            hard_failures += len(bad_urls)
            for cid, url in bad_urls[:10]:
                print(f"    FAIL caseId={cid!r} bad url {url!r}")
        print(f"  pipeline signals below correlate.py's default accept_threshold "
              f"({DEFAULT_ACCEPT_THRESHOLD}): {len(sub_threshold)}")
        if sub_threshold:
            # These should be structurally impossible under the current
            # correlate.py (it drops any candidate with relevance below
            # accept_threshold before a signal is ever built — see
            # `if relevance < accept_threshold: continue`), so their
            # presence means they were written by a run with a different
            # (or missing) threshold gate. Informational, not a hard
            # failure, since accept_threshold is a runtime-configurable
            # policy value, not a schema invariant.
            warnings += len(sub_threshold)
            for cid, judge, headline in sub_threshold[:10]:
                print(f"    WARN caseId={cid!r} judge={judge} headline={headline[:60]!r}")
        print(f"  taxonomy sub-fields (intersection_ids/capability_classes/"
              f"case_classes) with ids not in taxonomy.blocker_classes: {len(bad_taxonomy_ids)}")
        if bad_taxonomy_ids:
            # Structural invariant: these lists are only ever populated from
            # taxonomy.json blocker_classes keys (see pipeline/correlate.py),
            # so any other value means the signal was written outside that
            # code path.
            hard_failures += len(bad_taxonomy_ids)
            for cid, key, bid in bad_taxonomy_ids[:10]:
                print(f"    FAIL caseId={cid!r} taxonomy.{key} contains invalid id {bid!r}")
        print(f"  delta outside correlate.py's clamped 1-5 range: {len(bad_delta)}")
        if bad_delta:
            # Structural invariant: pipeline/correlate.py computes
            # `delta = max(1, min(5, round(maturity*relevance)))`, so any
            # persisted delta outside 1-5 means the signal bypassed that
            # clamp entirely.
            hard_failures += len(bad_delta)
            for cid, delta in bad_delta[:10]:
                print(f"    FAIL caseId={cid!r} delta={delta!r}")
        print(f"  scores.judge/scores.extraction_confidence non-numeric or "
              f"outside clamped [0,1] range: {len(bad_score_fields)}")
        if bad_score_fields:
            # Structural invariant: correlate.py's `_clamp01()` keeps both
            # fields within [0,1], so any persisted value outside that range
            # means the signal bypassed that clamp entirely.
            hard_failures += len(bad_score_fields)
            for cid, score_key, val in bad_score_fields[:10]:
                print(f"    FAIL caseId={cid!r} scores.{score_key}={val!r}")

    # --- data/capabilities.json ---------------------------------------------
    caps_path = DATA / "capabilities.json"
    if caps_path.exists():
        caps = _load(caps_path)
        print(f"\n=== data/capabilities.json ({len(caps)} top-level keys) ===")
        valid_labels = {meta["label"] for meta in tax["blocker_classes"].values()}
        bad_top_keys = [k for k in caps.keys() if k not in valid_labels]
        bad_case_refs = []
        bad_cap_fields = []
        for key, entries in caps.items():
            for entry in entries:
                if not isinstance(entry, list) or len(entry) < 3:
                    continue
                field, _desc, cids = entry[0], entry[1], entry[2]
                if field not in fields:
                    bad_cap_fields.append((key, field))
                for cid in cids:
                    if cid not in case_ids:
                        bad_case_refs.append((key, cid))
        print(f"  top-level keys not valid blocker labels: {len(bad_top_keys)}")
        if bad_top_keys:
            hard_failures += len(bad_top_keys)
            for k in bad_top_keys[:10]:
                print(f"    FAIL key {k!r}")
        print(f"  referenced case ids missing from cases.json: {len(bad_case_refs)}")
        if bad_case_refs:
            hard_failures += len(bad_case_refs)
            for key, cid in bad_case_refs[:10]:
                print(f"    FAIL {key!r} -> {cid!r}")
        print(f"  entry fields not valid taxonomy fields: {len(bad_cap_fields)}")
        if bad_cap_fields:
            hard_failures += len(bad_cap_fields)
            for key, field in bad_cap_fields[:10]:
                print(f"    FAIL {key!r} field={field!r}")

    # --- data/eval_pairs.json ------------------------------------------------
    eval_path = DATA / "eval_pairs.json"
    if eval_path.exists():
        eval_pairs = _load(eval_path)
        print(f"\n=== data/eval_pairs.json ({len(eval_pairs)} records) ===")
        bad_case_id = []
        bad_blocker_classes = []
        bad_field = []
        for i, pair in enumerate(eval_pairs):
            cid = pair.get("case_id")
            if cid is not None and cid not in case_ids:
                bad_case_id.append((i, cid))
            cap = pair.get("cap") or {}
            for bc in cap.get("blocker_classes", []) or []:
                if bc not in blocker_ids:
                    bad_blocker_classes.append((i, bc))
            field = cap.get("field")
            if field is not None and field not in fields:
                bad_field.append((i, field))
        print(f"  case_id not in cases.json: {len(bad_case_id)}")
        if bad_case_id:
            hard_failures += len(bad_case_id)
            for i, cid in bad_case_id[:10]:
                print(f"    FAIL pair[{i}] case_id={cid!r}")
        print(f"  cap.blocker_classes not valid taxonomy ids: {len(bad_blocker_classes)}")
        if bad_blocker_classes:
            hard_failures += len(bad_blocker_classes)
            for i, bc in bad_blocker_classes[:10]:
                print(f"    FAIL pair[{i}] blocker_class={bc!r}")
        print(f"  cap.field not a valid taxonomy field: {len(bad_field)}")
        if bad_field:
            hard_failures += len(bad_field)
            for i, field in bad_field[:10]:
                print(f"    FAIL pair[{i}] field={field!r}")

    # --- data/processed_capabilities.json ---------------------------------
    processed_path = DATA / "processed_capabilities.json"
    if processed_path.exists():
        processed = _load(processed_path)
        print(f"\n=== data/processed_capabilities.json ({len(processed)} records) ===")
        placeholder_rows = []
        source_ids: dict[str, int] = {}
        bad_proc_field = []
        bad_proc_bc = []
        bad_proc_maturity = []
        bad_proc_conf = []
        for rec in processed:
            sid = rec.get("source_id")
            if sid is not None:
                source_ids[sid] = source_ids.get(sid, 0) + 1
            cap = (rec.get("capability") or "").strip()
            title = (rec.get("source_title") or "").strip()
            # `pipeline/extract.py`'s `_heuristic_extract()` (the --dry-run
            # offline path) fills "capability" with a verbatim slice of the
            # paper title rather than a real generated description. If that
            # ever reaches processed_capabilities.json (e.g. a --dry-run
            # invocation whose output got merged into the live file), it's a
            # content-quality regression of the kind fixed previously (see
            # git history: "Purge leaked test-fixture rows...").
            if cap and title and cap == title:
                placeholder_rows.append((sid, cap))

            field = rec.get("field")
            if field is not None and field not in fields:
                bad_proc_field.append((sid, field))

            for bc in rec.get("blocker_classes", []) or []:
                if bc not in blocker_ids:
                    bad_proc_bc.append((sid, bc))

            maturity = rec.get("maturity")
            if maturity is not None and (
                not isinstance(maturity, (int, float)) or isinstance(maturity, bool)
                or not (1 <= maturity <= 5)
            ):
                bad_proc_maturity.append((sid, maturity))

            conf = rec.get("confidence")
            if conf is not None and (
                not isinstance(conf, (int, float)) or isinstance(conf, bool)
                or not (0 <= conf <= 1)
            ):
                bad_proc_conf.append((sid, conf))
        dup_source_ids = {k: v for k, v in source_ids.items() if v > 1}
        print(f"  capability text identical to source_title (heuristic/dry-run "
              f"placeholder rows): {len(placeholder_rows)}")
        if placeholder_rows:
            warnings += len(placeholder_rows)
            for sid, cap in placeholder_rows[:10]:
                print(f"    WARN source_id={sid!r} capability={cap[:70]!r}")
        print(f"  duplicate source_id (>1 capability extracted per paper, "
              f"informational): {len(dup_source_ids)}")
        if dup_source_ids:
            for sid, n in list(dup_source_ids.items())[:10]:
                print(f"    INFO source_id={sid!r} appears {n}x")
        print(f"  field not a valid taxonomy field: {len(bad_proc_field)}")
        if bad_proc_field:
            hard_failures += len(bad_proc_field)
            for sid, field in bad_proc_field[:10]:
                print(f"    FAIL source_id={sid!r} field={field!r}")
        print(f"  blocker_classes entries not valid taxonomy ids: {len(bad_proc_bc)}")
        if bad_proc_bc:
            hard_failures += len(bad_proc_bc)
            for sid, bc in bad_proc_bc[:10]:
                print(f"    FAIL source_id={sid!r} blocker_class={bc!r}")
        print(f"  maturity not numeric in [1,5]: {len(bad_proc_maturity)}")
        if bad_proc_maturity:
            hard_failures += len(bad_proc_maturity)
            for sid, maturity in bad_proc_maturity[:10]:
                print(f"    FAIL source_id={sid!r} maturity={maturity!r}")
        print(f"  confidence not numeric in [0,1]: {len(bad_proc_conf)}")
        if bad_proc_conf:
            hard_failures += len(bad_proc_conf)
            for sid, conf in bad_proc_conf[:10]:
                print(f"    FAIL source_id={sid!r} confidence={conf!r}")

    # --- data/fields.json ------------------------------------------------
    fields_path = DATA / "fields.json"
    if fields_path.exists():
        fields_json = _load(fields_path)
        print("\n=== data/fields.json ===")
        matches = fields_json == tax["fields"]
        print(f"  matches taxonomy.fields exactly: {matches}")
        if not matches:
            hard_failures += 1
            print(f"    FAIL fields.json={fields_json!r} vs taxonomy.fields={tax['fields']!r}")

    # --- data/seed_*.json ---------------------------------------------------
    # These are hand-authored/hand-edited pipeline inputs (wired in via
    # scripts/seed_to_cases.py), not pipeline output, so unlike the checks
    # above this validates *source* data against the same resolve_blocker()
    # fallback that seed_to_cases.py itself uses at ingest time.
    blocker_labels = {k: v["label"] for k, v in tax["blocker_classes"].items()}
    seed_paths = sorted(DATA.glob("seed_*.json"))
    if seed_paths:
        seed_required_keys = ("name", "era", "field", "why_stalled")
        seed_missing_keys = []
        seed_bad_field = []
        seed_fallback_blocker = []
        total_entries = 0
        for path in seed_paths:
            entries = _load(path)
            for i, e in enumerate(entries):
                total_entries += 1
                missing = [k for k in seed_required_keys if k not in e]
                if "blocker_class" not in e and "blocker_reason" not in e:
                    missing.append("blocker_class/blocker_reason")
                if missing:
                    seed_missing_keys.append((path.name, i, missing))

                field = e.get("field")
                if field is not None and field not in fields:
                    seed_bad_field.append((path.name, i, field))

                raw_blocker = e.get("blocker_class", e.get("blocker_reason"))
                if raw_blocker:
                    _key, _lbl, matched = _resolve_seed_blocker(raw_blocker, blocker_labels)
                    if not matched:
                        seed_fallback_blocker.append((path.name, i, raw_blocker))

        print(f"\n=== data/seed_*.json ({len(seed_paths)} files, {total_entries} entries) ===")
        print(f"  entries missing required keys (name/era/field/why_stalled/"
              f"blocker_class-or-blocker_reason): {len(seed_missing_keys)}")
        if seed_missing_keys:
            hard_failures += len(seed_missing_keys)
            for fname, i, missing in seed_missing_keys[:10]:
                print(f"    FAIL {fname}[{i}] missing {missing}")
        print(f"  entries with field not a valid taxonomy field: {len(seed_bad_field)}")
        if seed_bad_field:
            hard_failures += len(seed_bad_field)
            for fname, i, field in seed_bad_field[:10]:
                print(f"    FAIL {fname}[{i}] field={field!r}")
        print(f"  entries whose blocker_class/blocker_reason would silently fall "
              f"back to manufacturing.precision (no exact-id/exact-label/partial "
              f"match, mirroring seed_to_cases.py's resolve_blocker()): "
              f"{len(seed_fallback_blocker)}")
        if seed_fallback_blocker:
            # Structural: a typo here would resolve to the wrong blocker
            # class with zero warning anywhere else in the pipeline.
            hard_failures += len(seed_fallback_blocker)
            for fname, i, raw in seed_fallback_blocker[:10]:
                print(f"    FAIL {fname}[{i}] blocker_class/blocker_reason={raw!r} unresolved")

    print(f"\n=== summary ===")
    print(f"  hard failures: {hard_failures}")
    print(f"  warnings: {warnings}")
    return 1 if hard_failures else 0


if __name__ == "__main__":
    sys.exit(main())
