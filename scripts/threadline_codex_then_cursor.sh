#!/usr/bin/env bash
# threadline_codex_then_cursor.sh — Codex CLI → Cursor CLI failover chain
#
# Usage:
#   source scripts/threadline_codex_then_cursor.sh
#   python -m pipeline.run --judge --extract-limit 10
#
# When to use this:
#   Both Anthropic AND OpenAI API quotas are exhausted (or you have no API keys).
#   This chain uses the Codex CLI first (ChatGPT Plus subscription auth — no
#   OPENAI_API_KEY required), then fails over to the Cursor agent CLI.
#
# Prerequisites:
#   1. Codex CLI on PATH: https://github.com/openai/codex
#      Auth: OPENAI_API_KEY (optional) or ChatGPT Plus subscription login.
#   2. Cursor CLI on PATH (Cursor IDE ≥3.7), authenticated:
#      cursor agent login
#      cursor agent status   # should exit 0

# ── Model resolution ──────────────────────────────────────────────────────────
# Honour existing THREADLINE_CODEX_MODEL / THREADLINE_CURSOR_MODEL env vars if
# already set; otherwise fall back to the same defaults baked into llm.py so the
# script stays consistent with the Python code.
_codex_model="${THREADLINE_CODEX_MODEL:-gpt-5.4}"
_cursor_model="${THREADLINE_CURSOR_MODEL:-composer-2.5-fast}"

# ── Failover chains: Codex CLI → Cursor CLI (no Claude, no OpenAI SDK) ────────
# gate  → cheap/fast model for triage; codex falls over to cursor on quota
# extract → full JSON extraction; codex falls over to cursor on quota
# judge   → relevance scoring; codex falls over to cursor on quota
export THREADLINE_GATE="codex:${_codex_model},cursor:${_cursor_model}"
export THREADLINE_EXTRACT="codex:${_codex_model},cursor:${_cursor_model}"
export THREADLINE_JUDGE="codex:${_codex_model},cursor:${_cursor_model}"

echo "[threadline] LLM chains set to Codex CLI → Cursor CLI (no Claude/OpenAI API):"
echo "  GATE    = $THREADLINE_GATE"
echo "  EXTRACT = $THREADLINE_EXTRACT"
echo "  JUDGE   = $THREADLINE_JUDGE"
echo ""
echo "[threadline] Tip: run in batches of 10 to stay within per-session limits:"
echo "  python -m pipeline.run --judge --extract-limit 10"

if ! command -v codex &>/dev/null; then
    echo "[threadline] WARNING: 'codex' binary not found on PATH — install from https://github.com/openai/codex"
fi

if ! command -v cursor &>/dev/null; then
    echo "[threadline] WARNING: 'cursor' binary not found on PATH — install Cursor IDE first."
elif ! cursor agent status &>/dev/null 2>&1; then
    echo "[threadline] WARNING: cursor agent is not authenticated. Run: cursor agent login"
fi
