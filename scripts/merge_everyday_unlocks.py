#!/usr/bin/env python3
"""
merge_everyday_unlocks.py — Merge the rich "everyday unlock" cases into
data/cases.json with a timestamped backup and dedup by id + normalized title.

These cases are authored in the full rich schema (see gen_everyday_unlocks.py),
so they are appended directly rather than run through the heuristic
seed_to_cases expander.

Usage:
    python scripts/merge_everyday_unlocks.py --dry-run   # report only
    python scripts/merge_everyday_unlocks.py             # backup, merge, rebuild site
"""
from __future__ import annotations
import argparse, importlib.util, json, re, shutil, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES = DATA / "cases.json"
GEN = ROOT / "scripts" / "gen_everyday_unlocks.py"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _id_utils import unique_suffix, atomic_write_json  # noqa: E402

STOPS = {"the", "a", "an", "of", "in", "for", "on", "at", "to", "and", "or",
         "by", "with", "from", "vs", "via", "per", "its", "into", "your"}


def load_new_cases(gen_path: Path) -> list[dict]:
    # ensure sibling modules (everyday_unlocks_lib) are importable
    sys.path.insert(0, str(gen_path.parent))
    spec = importlib.util.spec_from_file_location(gen_path.stem, gen_path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    return list(mod.CASES)


def norm_title(t: str) -> str:
    return re.sub(r"\s+", " ", t.lower().strip())


def make_id(title: str, used: set) -> str:
    words = [w.lower() for w in re.sub(r"[^a-zA-Z0-9\s]", "", title).split()
             if w.lower() not in STOPS]
    # try initials, then growing concatenations
    candidates = []
    if words:
        candidates.append("".join(w[0] for w in words)[:12])
        for n in range(1, len(words) + 1):
            candidates.append("".join(w[:3] for w in words[:n])[:12])
    base = re.sub(r"[^a-z0-9]", "", title.lower())[:10] or "case"
    candidates.append(base)
    for cand in candidates:
        if cand and cand not in used:
            return cand
    # None of the short candidates are free -- fall back to the shared
    # collision-safe numeric-suffix scheme (also used by seed_to_cases.py /
    # gen_programmatic.py / gen_prog*.py via _id_utils.unique_id()).
    return unique_suffix(base, used, maxlen=10)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--gen", default=str(GEN), help="path to a wave generator file defining CASES")
    ap.add_argument("--wave", type=int, default=1, help="wave number to stamp on records")
    args = ap.parse_args()

    gen_path = Path(args.gen).resolve()
    new_cases = load_new_cases(gen_path)
    existing = json.loads(CASES.read_text()) if CASES.exists() else []
    used_ids = {c.get("id") for c in existing}
    used_titles = {norm_title(c.get("title", "")) for c in existing}

    print(f"[merge] existing cases: {len(existing)}")
    print(f"[merge] candidate new cases: {len(new_cases)}")

    added, skipped = [], []
    for c in new_cases:
        nt = norm_title(c["title"])
        if nt in used_titles:
            skipped.append(c["title"])
            continue
        cid = make_id(c["title"], used_ids)
        used_ids.add(cid)
        used_titles.add(nt)
        record = {
            "id": cid, "title": c["title"], "era": c["era"],
            "status": c["status"], "score": c["score"], "from": c["from"],
            "unlocks": c["unlocks"], "blurb": c["blurb"], "then": c["then"],
            "blocker": c["blocker"], "blockerType": c["blockerType"],
            "unlock": c["unlock"], "now": c["now"], "impact": c["impact"],
            "diff": c["diff"], "source": "everyday-unlocks",
            "wave": args.wave, "confidence": 0.85,
        }
        added.append(record)

    print(f"[merge] will add: {len(added)} | skipped dup-title: {len(skipped)}")
    if skipped:
        print("        skipped:", ", ".join(skipped))

    if args.dry_run:
        print("[merge] dry-run, nothing written.")
        return 0

    # backup
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = DATA / f"cases.backup.{stamp}.json"
    shutil.copy2(CASES, backup)
    print(f"[merge] backup written: {backup.name}")

    merged = existing + added
    atomic_write_json(CASES, merged, indent=1, ensure_ascii=False)
    print(f"[merge] wrote {len(merged)} total cases to {CASES.relative_to(ROOT)}")

    # rebuild site
    try:
        sys.path.insert(0, str(ROOT))
        from pipeline import build_site
        build_site.run()
        print("[merge] site rebuilt (site/data.js)")
    except Exception as e:
        print(f"[merge] site rebuild skipped: {e}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
