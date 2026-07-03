"""test_docs.py — guard against README.md / CLAUDE.md doc drift.

Checks that flags/env vars/endpoints that materially affect pipeline usage
stay documented in both top-level docs. Pure string checks — no imports of
pipeline internals, so this doesn't drift out of sync with code changes that
don't touch these specific surfaces.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CLAUDE = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


def test_parallelism_flags_documented_in_readme():
    for needle in (
        "--min-confidence",
        "--seed-workers",
        "--extract-workers",
        "--judge-workers",
        "--source ",
        "--sources-config",
        "--no-ingest",
        "--cases-github",
        "THREADLINE_EXTRACT_WORKERS",
        "THREADLINE_SEED_WORKERS",
        "THREADLINE_JUDGE_WORKERS",
    ):
        assert needle in README, f"{needle!r} missing from README.md"


def test_parallelism_flags_documented_in_claude_md():
    for needle in (
        "--min-confidence",
        "--seed-workers",
        "--extract-workers",
        "--judge-workers",
        "--source ",
        "--sources-config",
        "--no-ingest",
        "--cases-github",
        "THREADLINE_EXTRACT_WORKERS",
        "THREADLINE_SEED_WORKERS",
        "THREADLINE_JUDGE_WORKERS",
    ):
        assert needle in CLAUDE, f"{needle!r} missing from CLAUDE.md"


def test_fastapi_endpoint_list_complete():
    for doc_name, text in (("README.md", README), ("CLAUDE.md", CLAUDE)):
        for endpoint in ("/health", "/stats", "/taxonomy", "/fields", "/cases",
                         "/cases/{case_id}", "/signals", "/runs"):
            assert endpoint in text, f"{endpoint!r} missing from {doc_name}"


def test_utility_make_targets_documented():
    for doc_name, text in (("README.md", README), ("CLAUDE.md", CLAUDE)):
        assert "make status" in text, f"'make status' missing from {doc_name}"
        assert "make eval" in text, f"'make eval' missing from {doc_name}"
