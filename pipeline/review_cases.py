"""
review_cases.py — interactive review of mined case candidates.

Walks data/case_candidates.json one candidate at a time:

  [a] accept — append to data/cases.json (schema fields + source_url),
               mark page "published" in the ledger, rebuild site at the end
  [e] edit   — open the candidate JSON in $EDITOR, then re-prompt
  [r] reject — drop it, mark page "rejected_review" in the ledger
  [s] skip   — keep in candidates for a later pass
  [q] quit   — save and exit

State is flushed after every decision, so quitting mid-review is safe.

Usage:
    python -m pipeline.review_cases
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

from . import build_site
from .auto_accept import parse_confidence
from .ingest_cases import CASE_KEYS, _validate

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASES = DATA / "cases.json"
CANDIDATES = DATA / "case_candidates.json"
LEDGER = DATA / "seen_case_pages.json"
TAXONOMY = ROOT / "taxonomy.json"


def _show(rec: dict, pos: int, total: int) -> None:
    print("\n" + "=" * 72)
    print(f"[{pos}/{total}] {rec['title']}  ({rec.get('era', '?')})  "
          f"score {rec.get('score')}  conf {rec.get('confidence', '?')}")
    print(f"  field: {rec.get('from')}  blocker: {rec.get('blockerType')}  "
          f"unlocks: {', '.join(rec.get('unlocks', [])) or '—'}")
    print(f"  url: {rec.get('source_url', '')}")
    print(f"\n  blurb:   {rec.get('blurb', '')}")
    print(f"  then:    {rec.get('then', '')}")
    print(f"  blocker: {rec.get('blocker', '')}")
    for label, rows in (("impact", rec.get("impact", [])), ("diff", rec.get("diff", []))):
        if rows:
            print(f"  {label}:")
            for row in rows:
                print(f"    - {' | '.join(map(str, row))}")


def _edit(rec: dict) -> dict:
    editor = os.environ.get("EDITOR", "vi")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(rec, f, indent=1)
        path = f.name
    subprocess.run([editor, path])
    try:
        edited = json.loads(Path(path).read_text())
    except json.JSONDecodeError as e:
        print(f"  !! invalid JSON after edit ({e}); keeping original")
        edited = rec
    finally:
        os.unlink(path)
    return edited


def run() -> None:
    cases = json.loads(CASES.read_text()) if CASES.exists() else []
    candidates = json.loads(CANDIDATES.read_text()) if CANDIDATES.exists() else []
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    tax = json.loads(TAXONOMY.read_text())
    if not candidates:
        print("[review] no candidates — run: python -m pipeline.ingest_cases")
        return

    def _flush() -> None:
        CASES.write_text(json.dumps(cases, indent=1, ensure_ascii=False))
        CANDIDATES.write_text(json.dumps(candidates, indent=1, ensure_ascii=False))
        LEDGER.write_text(json.dumps(ledger, indent=1, ensure_ascii=False))

    accepted = 0
    total = len(candidates)
    i = 0
    while i < len(candidates):
        rec = candidates[i]
        _show(rec, i + 1, total)
        try:
            choice = input("\n[a]ccept  [e]dit  [r]eject  [s]kip  [q]uit > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            choice = "q"

        if choice == "a":
            used_ids = ({c["id"] for c in cases}
                        | {c["id"] for j, c in enumerate(candidates) if j != i})
            err = _validate(rec, tax, used_ids)
            if err:
                print(f"  !! invalid ({err}); keeping in queue")
                i += 1
                continue
            published = {k: rec[k] for k in CASE_KEYS if k in rec}
            published["source_url"] = rec.get("source_url", "")
            published["confidence"] = parse_confidence(
                rec.get("confidence"), title=rec.get("title", "?"), log_prefix="[review]"
            )
            cases.append(published)
            ledger[rec.get("source_page", rec["title"])] = "published"
            candidates.pop(i)
            accepted += 1
            _flush()
            print(f"  -> accepted into cases.json ({len(cases)} cases)")
        elif choice == "e":
            edited = _edit(rec)
            used_ids = ({c["id"] for c in cases}
                        | {c["id"] for j, c in enumerate(candidates) if j != i})
            err = _validate(edited, tax, used_ids)
            if err:
                print(f"  !! invalid edit ({err}); keeping original")
            else:
                candidates[i] = edited
                _flush()
            # re-show same item next loop iteration
        elif choice == "r":
            ledger[rec.get("source_page", rec["title"])] = "rejected_review"
            candidates.pop(i)
            _flush()
            print("  -> rejected")
        elif choice == "q":
            break
        else:  # skip
            i += 1

    _flush()
    print(f"\n[review] accepted {accepted}, {len(candidates)} candidates remain")
    if accepted:
        build_site.run()
        print("[review] site rebuilt — open site/index.html")


if __name__ == "__main__":
    run()
