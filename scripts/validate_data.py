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


def _norm(s: str) -> str:
    """Normalize text for fuzzy comparison (mirrors pipeline/correlate.py _norm)."""
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _load(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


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

    dup_ids = {k: v for k, v in ids_seen.items() if v > 1}
    dup_titles = {k: v for k, v in titles_seen.items() if v > 1}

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

    # --- data/signals.json --------------------------------------------------
    signals_path = DATA / "signals.json"
    if signals_path.exists():
        signals = _load(signals_path)
        print(f"\n=== data/signals.json ({len(signals)} records) ===")
        orphan_case_ids = []
        bad_urls = []
        for s in signals:
            cid = s.get("caseId")
            if cid is not None and cid not in case_ids:
                orphan_case_ids.append((s, cid))
            for src in s.get("sources", []) or []:
                url = src.get("url", "")
                if not URL_RE.match(url):
                    bad_urls.append((cid, url))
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
            cap = pair.get("cap", {})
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

    print(f"\n=== summary ===")
    print(f"  hard failures: {hard_failures}")
    print(f"  warnings: {warnings}")
    return 1 if hard_failures else 0


if __name__ == "__main__":
    sys.exit(main())
