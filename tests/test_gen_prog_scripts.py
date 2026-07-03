"""Guardrail tests for scripts/gen_prog2.py .. gen_prog24.py and
scripts/gen_programmatic.py.

Round-1 fix: these files used to run their cases.json-mutating logic as
unguarded module-level code (no `if __name__ == "__main__":`), and emitted
a schema incompatible with the canonical case schema used everywhere else
(`data/cases.json`, `pipeline/build_site.py`, `site/index.html`).

These tests guard against regressions:
  - importing the module must NOT touch data/cases.json (no module-level
    read/write, no accidental mutation from e.g. pytest collection).
  - the module must expose a `main(dry_run=...)` guarded by
    `if __name__ == "__main__":` with a `--dry-run` CLI flag.
  - `make_case()` must emit the canonical rich-schema keys ('from', 'score',
    'blurb', 'then', 'blocker', 'now', 'impact', 'diff') and NOT the legacy
    incompatible keys ('field', 'stalled', 'impactScore', 'why_stalled').
"""
import glob
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"

GEN_PROG_FILES = sorted(
    {Path(p) for p in glob.glob(str(SCRIPTS_DIR / "gen_prog*.py"))}
    | {SCRIPTS_DIR / "gen_programmatic.py"}
)

CANONICAL_KEYS = {"from", "score", "blurb", "then", "blocker", "now", "impact", "diff"}
LEGACY_KEYS = {"field", "stalled", "impactScore", "why_stalled", "maturity"}


def _load_module(path: Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(path.stem + "_test_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_no_module_level_execution_guard_present(path):
    text = path.read_text()
    assert 'if __name__ == "__main__":' in text, f"{path.name} missing __main__ guard"


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_dry_run_flag_supported(path):
    text = path.read_text()
    assert "--dry-run" in text, f"{path.name} missing --dry-run flag"


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_backup_before_write(path):
    text = path.read_text()
    assert "shutil.copy2" in text, f"{path.name} missing backup via shutil.copy2"


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_importing_module_does_not_touch_cases_json(path, tmp_path, monkeypatch):
    cases_path = REPO_ROOT / "data" / "cases.json"
    before_mtime = cases_path.stat().st_mtime_ns
    before_size = cases_path.stat().st_size

    mod = _load_module(path)

    after_mtime = cases_path.stat().st_mtime_ns
    after_size = cases_path.stat().st_size
    assert before_mtime == after_mtime, f"importing {path.name} modified cases.json mtime"
    assert before_size == after_size, f"importing {path.name} modified cases.json size"
    assert hasattr(mod, "main"), f"{path.name} should expose main()"


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_make_case_emits_canonical_schema(path):
    mod = _load_module(path)
    entry = mod.ENTRIES[0]
    name, era, field, blocker_key, why_stalled = entry
    case = mod.make_case(name, era, field, blocker_key, why_stalled)
    missing = CANONICAL_KEYS - case.keys()
    assert not missing, f"{path.name} make_case() missing canonical keys: {missing}"
    present_legacy = LEGACY_KEYS & case.keys()
    assert not present_legacy, f"{path.name} make_case() still emits legacy keys: {present_legacy}"
    assert isinstance(case["impact"], list) and all(
        isinstance(pair, list) and len(pair) == 2 for pair in case["impact"]
    ), f"{path.name} impact must be a list of [stat, label] pairs"
    assert isinstance(case["diff"], list) and all(
        isinstance(row, list) and len(row) == 3 for row in case["diff"]
    ), f"{path.name} diff must be a list of [dim, before, after] triples"


@pytest.mark.parametrize("path", GEN_PROG_FILES, ids=lambda p: p.name)
def test_cli_dry_run_does_not_write(path):
    cases_path = REPO_ROOT / "data" / "cases.json"
    before_mtime = cases_path.stat().st_mtime_ns
    result = subprocess.run(
        [sys.executable, str(path), "--dry-run"],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert "dry-run" in result.stdout.lower()
    after_mtime = cases_path.stat().st_mtime_ns
    assert before_mtime == after_mtime, f"{path.name} --dry-run modified cases.json"
