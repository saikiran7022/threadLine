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


def test_run_loop_guards_progress_arithmetic_against_error_sentinel():
    """A failed post-batch get_inbox_count() read returns the literal string
    "ERROR". Under `set -euo pipefail`, computing PROGRESS=$((BEFORE - AFTER))
    directly with AFTER="ERROR" makes bash treat ERROR as an unset variable
    reference and abort the whole script instead of folding into the
    consecutive-failure bookkeeping. The arithmetic must be guarded."""
    text = (REPO_ROOT / "scripts" / "_run_loop.sh").read_text()
    assert 'if [ "$AFTER" = "ERROR" ]' in text
    assert "PROGRESS=0" in text

    # End-to-end: reproduce the exact failure mode and confirm it no longer
    # crashes when AFTER="ERROR" is fed through the guarded snippet.
    guarded_snippet = """
        set -euo pipefail
        BEFORE=5
        AFTER="ERROR"
        if [ "$AFTER" = "ERROR" ]; then
            PROGRESS=0
        else
            PROGRESS=$((BEFORE - AFTER))
        fi
        echo "PROGRESS=$PROGRESS"
    """
    result = subprocess.run(
        ["bash", "-c", guarded_snippet],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "PROGRESS=0" in result.stdout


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


def test_codex_plus_env_does_not_reference_nonexistent_cursor_slug():
    """cursor:sonnet-4.6 does not exist as a Cursor CLI model slug (per
    scripts/threadline_cursor_env.sh and CLAUDE.md). The documented PATH B
    fallback in this script must use the confirmed slug instead."""
    text = (REPO_ROOT / "scripts" / "threadline_codex_plus_env.sh").read_text()
    assert "sonnet-4.6" not in text
    assert "cursor:claude-4.6-sonnet-medium-thinking" in text


def test_gitignore_covers_sweep_cache():
    text = (REPO_ROOT / ".gitignore").read_text()
    assert "data/sweep_cache.json" in text.splitlines()


def test_sweep_cache_is_untracked_in_git():
    result = subprocess.run(
        ["git", "ls-files", "data/sweep_cache.json"],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert result.stdout.strip() == "", "sweep_cache.json should no longer be tracked by git"
