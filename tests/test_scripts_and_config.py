"""Sanity checks for repo scaffolding: Makefile, scripts/_run_loop.sh,
.gitignore, and .cursorrules.

These are static/textual checks (no live LLM calls, no network) that guard
against regressions in round-1 fixes:
  - _run_loop.sh: REPO must be derived from BASH_SOURCE, not hardcoded; the
    cursor env script must be sourced without piping (which would run it in
    a subshell and discard exported vars).
  - Makefile: 'status' target must be listed in .PHONY.
  - .gitignore: '.pytest_cache/' must be ignored.
  - .cursorrules: must describe the actual auto-accept behavior, not the
    stale "never auto-publish" claim.
"""
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_run_loop_repo_is_derived_not_hardcoded():
    text = (REPO_ROOT / "scripts" / "_run_loop.sh").read_text()
    assert "/home/saikiran" not in text, "hardcoded REPO path should be removed"
    assert 'REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"' in text


def test_run_loop_sources_cursor_env_without_pipe():
    text = (REPO_ROOT / "scripts" / "_run_loop.sh").read_text()
    # The `source ... | tee` pattern runs source in a subshell, discarding
    # any `export` it performs. Make sure that pattern is gone.
    assert not re.search(r"source scripts/threadline_cursor_env\.sh[^\n]*\|", text)
    assert "source scripts/threadline_cursor_env.sh >>" in text


def test_run_loop_sh_is_syntactically_valid():
    result = subprocess.run(
        ["bash", "-n", str(REPO_ROOT / "scripts" / "_run_loop.sh")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_makefile_status_target_in_phony():
    text = (REPO_ROOT / "Makefile").read_text()
    phony_line = next(line for line in text.splitlines() if line.startswith(".PHONY:"))
    targets = phony_line.split(":", 1)[1].split()
    assert "status" in targets


def test_gitignore_covers_pytest_cache():
    text = (REPO_ROOT / ".gitignore").read_text()
    assert ".pytest_cache/" in text.splitlines() or ".pytest_cache" in text


def test_cursorrules_reflects_auto_accept_behavior():
    text = (REPO_ROOT / ".cursorrules").read_text()
    assert "auto_accept.py" in text
    assert "confidence" in text
    assert "Never auto-publish mined cases" not in text
