"""test_docs_semantic.py — guard against docs re-drifting on the semantic-recall
(embeddings) subsystem.

Round 3 fix: CLAUDE.md previously claimed `--auto`'s step 5 was "semantic
recall + LLM judge scoring", but `pipeline/run.py` never passes
`use_semantic=True` to `correlate.run()` and has no `--semantic` flag —
semantic recall is only reachable via `python -m pipeline.correlate
--semantic` / `python -m pipeline.eval_matcher --semantic`. These checks are
pure string assertions (no pipeline imports) so they stay decoupled from
unrelated code changes.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
CLAUDE = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")


def test_embedding_env_vars_documented_in_readme():
    for needle in (
        "THREADLINE_EMBED",
        "THREADLINE_SEMANTIC_TAU",
        "THREADLINE_TOPN_PER_CASE",
    ):
        assert needle in README, f"{needle!r} missing from README.md"


def test_embedding_env_vars_documented_in_claude_md():
    for needle in (
        "THREADLINE_EMBED",
        "THREADLINE_SEMANTIC_TAU",
        "THREADLINE_TOPN_PER_CASE",
    ):
        assert needle in CLAUDE, f"{needle!r} missing from CLAUDE.md"


def test_semantic_recall_documented_as_opt_in_not_default():
    for doc_name, text in (("README.md", README), ("CLAUDE.md", CLAUDE)):
        assert "pipeline.correlate --semantic" in text, (
            f"opt-in `--semantic` CLI invocation missing from {doc_name}"
        )
        assert "opt-in" in text.lower(), (
            f"{doc_name} should describe semantic recall as opt-in"
        )


def test_claude_md_auto_step5_does_not_overclaim_semantic_recall():
    # The old bullet read "Correlate + judge — semantic recall + LLM judge
    # scoring", implying --auto runs semantic recall by default. It doesn't:
    # run.py never sets use_semantic=True. Guard against the overclaim
    # regressing while still allowing the bullet to mention semantic recall
    # as long as it's clearly scoped as non-default elsewhere nearby.
    idx = CLAUDE.find("Correlate + judge")
    assert idx != -1, "step 5 bullet missing from CLAUDE.md"
    window = CLAUDE[idx: idx + 400]
    assert "not" in window.lower() or "opt-in" in window.lower(), (
        "CLAUDE.md's --auto step 5 bullet should clarify semantic recall "
        "is not part of the default path"
    )


def test_cursor_backup_script_models_match_active_path_a():
    # scripts/threadline_cursor_env.sh's active (uncommented) block is
    # "PATH A", which exports gpt-5.4-mini-medium / claude-4.6-sonnet-medium-thinking /
    # claude-opus-4-8-thinking-high — not composer-2.5-fast / composer-2.5.
    assert "gpt-5.4-mini-medium" in CLAUDE
    assert "claude-4.6-sonnet-medium-thinking" in CLAUDE
    assert "claude-opus-4-8-thinking-high" in CLAUDE


def test_roadmap_does_not_claim_embedding_matching_is_future_work():
    # The old roadmap bullet "Embedding-based fuzzy matching to complement
    # taxonomy intersection" implied the capability doesn't exist yet, but
    # pipeline/embeddings.py + correlate.py --semantic already implement it.
    assert "Embedding-based fuzzy matching to complement taxonomy intersection" not in README
