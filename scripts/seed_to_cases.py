#!/usr/bin/env python3
"""
Convert raw seed entries (name/era/field/blocker_class/why_stalled)
to full ThreadLine case schema WITHOUT requiring an API key.

Usage:
  python -m scripts.seed_to_cases [--dry-run] [--threshold 0.75]
"""

import json, re, sys, hashlib, os, glob, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# ── Taxonomy ──────────────────────────────────────────────────────────────────
TAX = json.load(open(ROOT / "taxonomy.json"))
BLOCKER_LABELS = {k: v["label"] for k, v in TAX["blocker_classes"].items()}
BLOCKER_LABEL_SET = set(BLOCKER_LABELS.values())
VALID_FIELDS = set(TAX["fields"])

# Map blocker class → typical "unlocks" fields (what solving it would unblock)
BLOCKER_TO_UNLOCKS = {
    "energy.density":           ["Energy", "Transport", "Aerospace"],
    "compute.cost":             ["Computing & AI", "Manufacturing"],
    "material.limits":          ["Materials & Chem", "Manufacturing", "Aerospace"],
    "extraction.cost":          ["Earth & Resources", "Energy"],
    "interface.efficiency":     ["Energy", "Materials & Chem"],
    "regulation.trust":         ["Manufacturing", "Transport"],
    "manufacturing.precision":  ["Manufacturing", "Computing & AI"],
    "sensing.observability":    ["Computing & AI", "Earth & Resources"],
    "autonomy.control":         ["Computing & AI", "Transport"],
    "forecasting.uncertainty":  ["Earth & Resources", "Computing & AI"],
}

def resolve_blocker(raw: str) -> tuple[str, str]:
    """Return (blocker_key, label). Accepts dot-key or label."""
    if raw in BLOCKER_LABELS:
        return raw, BLOCKER_LABELS[raw]
    for k, lbl in BLOCKER_LABELS.items():
        if lbl.lower() == raw.lower():
            return k, lbl
    # partial match
    for k, lbl in BLOCKER_LABELS.items():
        if k in raw.lower() or raw.lower() in lbl.lower():
            return k, lbl
    return "manufacturing.precision", BLOCKER_LABELS["manufacturing.precision"]

def make_id(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:40]

def make_score(blocker_key: str, field: str) -> int:
    """Heuristic impact score 25-75."""
    base = {
        "energy.density": 65, "compute.cost": 50, "material.limits": 60,
        "extraction.cost": 40, "interface.efficiency": 50, "regulation.trust": 45,
        "manufacturing.precision": 55, "sensing.observability": 45,
        "autonomy.control": 55, "forecasting.uncertainty": 35,
    }.get(blocker_key, 50)
    return base

def make_blurb(name: str, why_stalled: str, blocker_label: str) -> str:
    """One punchy sentence."""
    why = why_stalled.rstrip(".")
    # Trim to ~120 chars
    if len(why) > 120:
        why = why[:117] + "…"
    return f"{why}."

def make_then(name: str, era: str, field: str, why_stalled: str) -> str:
    return (
        f"{name} represented a significant push in {field} ({era}). "
        f"The project drew investment and research attention as a potential breakthrough, "
        f"but encountered a fundamental barrier that prevented it from reaching commercial "
        f"or operational scale. {why_stalled}"
    )

def make_blocker_text(why_stalled: str, blocker_label: str) -> str:
    return (
        f"The core blocker was {blocker_label.lower()}. {why_stalled} "
        f"This barrier was not unique to this project — it represents a class of "
        f"challenges that has stalled multiple initiatives in this domain."
    )

def make_impact(name: str, field: str, blocker_label: str) -> list:
    field_stakes = {
        "Energy": ["Global energy supply", "CO2 reduction potential", "Grid decarbonisation", "Energy security"],
        "Transport": ["Global mobility", "Logistics efficiency", "Carbon from transport", "Infrastructure investment"],
        "Aerospace": ["Space access", "Aviation efficiency", "Satellite services", "National security"],
        "Computing & AI": ["AI capability", "Compute availability", "Data processing", "Digital infrastructure"],
        "Materials & Chem": ["Manufacturing capability", "Performance frontier", "Supply chain", "Industrial productivity"],
        "Manufacturing": ["Production efficiency", "Cost reduction", "Quality improvement", "Supply resilience"],
        "Consumer Tech": ["Product capability", "Market size", "Consumer experience", "Technology access"],
        "Earth & Resources": ["Resource availability", "Environmental impact", "Food/water security", "Climate mitigation"],
    }
    stakes = field_stakes.get(field, ["Industrial impact", "Research value", "Technology frontier", "Economic potential"])
    return [
        [stakes[0], f"Advancing {name} would reshape {field.lower()} capabilities globally"],
        [stakes[1], f"Solving {blocker_label.lower()} unlocks adjacent innovations across sectors"],
        [stakes[2], f"The barrier has held back progress since {name.split('(')[0].strip()} stalled"],
        [stakes[3], f"Multiple downstream applications depend on this unresolved problem"],
    ]

def make_diff(blocker_label: str, why_stalled: str) -> list:
    return [
        [blocker_label, "Target performance", "Achieved performance (insufficient)"],
        ["Development status", "Commercial/operational deployment", "Research/prototype only"],
        ["Cost trajectory", "Projected viable", "Actual cost remains prohibitive"],
    ]

def entry_to_case(entry: dict, existing_ids: set) -> dict | None:
    name = entry.get("name", "").strip()
    if not name:
        return None

    era = entry.get("era", "").strip()
    field = entry.get("field", "").strip()
    if field not in VALID_FIELDS:
        # best-effort mapping
        for vf in VALID_FIELDS:
            if vf.lower() in field.lower() or field.lower() in vf.lower():
                field = vf
                break
        else:
            field = "Manufacturing"

    raw_blocker = entry.get("blocker_class", entry.get("blocker_reason", "manufacturing.precision"))
    blocker_key, blocker_label = resolve_blocker(raw_blocker)
    why_stalled = entry.get("why_stalled", entry.get("blocker_reason", "")).strip()

    case_id = make_id(name)
    # Avoid duplicate IDs
    if case_id in existing_ids:
        return None

    unlocks_pool = BLOCKER_TO_UNLOCKS.get(blocker_key, ["Manufacturing"])
    unlocks = [u for u in unlocks_pool if u != field][:2] or [unlocks_pool[0]]

    return {
        "id": case_id,
        "title": name,
        "era": era,
        "status": "stalled",
        "score": make_score(blocker_key, field),
        "from": field,
        "unlocks": unlocks,
        "blurb": make_blurb(name, why_stalled, blocker_label),
        "then": make_then(name, era, field, why_stalled),
        "blocker": make_blocker_text(why_stalled, blocker_label),
        "blockerType": blocker_label,
        "unlock": "",
        "now": "",
        "impact": make_impact(name, field, blocker_label),
        "diff": make_diff(blocker_label, why_stalled),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--seed-dir", default=str(DATA))
    args = ap.parse_args()

    seed_pattern = os.path.join(args.seed_dir, "seed_*.json")
    seed_files = sorted(glob.glob(seed_pattern))
    print(f"Found {len(seed_files)} seed files")

    existing = json.load(open(DATA / "cases.json"))
    existing_ids = {c["id"] for c in existing}
    existing_names = {c["title"].lower() for c in existing}
    print(f"Existing cases: {len(existing)}")

    new_cases = []
    skipped = 0
    for sf in seed_files:
        entries = json.load(open(sf))
        for entry in entries:
            name = entry.get("name", "")
            # Skip if name already in cases (fuzzy)
            if name.lower() in existing_names:
                skipped += 1
                continue
            case_id = make_id(name)
            if case_id in existing_ids:
                skipped += 1
                continue
            case = entry_to_case(entry, existing_ids)
            if case:
                new_cases.append(case)
                existing_ids.add(case["id"])
                existing_names.add(name.lower())

    print(f"Skipped (already exist): {skipped}")
    print(f"New cases to add: {len(new_cases)}")

    if args.dry_run:
        print("[dry-run] Not writing.")
        return

    all_cases = existing + new_cases
    with open(DATA / "cases.json", "w") as f:
        json.dump(all_cases, f, indent=1)
    print(f"Written: {len(all_cases)} total cases → data/cases.json")

if __name__ == "__main__":
    main()
