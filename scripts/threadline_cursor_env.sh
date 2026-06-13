#!/usr/bin/env bash
# threadline_cursor_env.sh — switch ThreadLine pipeline to Cursor agent CLI
#
# Usage:
#   source scripts/threadline_cursor_env.sh
#   python -m pipeline.run --judge --extract-limit 25
#
# When to use this:
#   Anthropic / Claude session limit or quota exhaustion AND you have Cursor
#   CLI authenticated on this machine (cursor agent login already run).
#   No OPENAI_API_KEY or other cloud key required — uses your Cursor account.
#
# Prerequisites:
#   1. `cursor` binary on PATH  (Cursor IDE ≥3.7)
#   2. Run `cursor agent login` once to authenticate (or set CURSOR_API_KEY)
#   3. `cursor agent status` to verify auth before running the pipeline
#
# Available models (run `cursor agent --list-models` to see the full list):
#   composer-2.5-fast  — fast, default
#   composer-2.5       — more capable
#   claude-fable-5-high / claude-fable-5-thinking-high — high quality
#   gpt-5.3-codex      — GPT-5 Codex series
#
# Two paths — pick one and uncomment:

# ── PATH A: Cursor only (all roles) ──────────────────────────────────────────
# gate  → composer-2.5-fast (cheap, fast triage)
# extract → composer-2.5 (more capable for structured JSON)
# judge   → composer-2.5 (relevance scoring)
export THREADLINE_CURSOR_MODEL="${THREADLINE_CURSOR_MODEL:-composer-2.5-fast}"
export THREADLINE_GATE="cursor:composer-2.5-fast"
export THREADLINE_EXTRACT="cursor:composer-2.5"
export THREADLINE_JUDGE="cursor:composer-2.5"

# ── PATH B: Claude → Cursor fallback chain ────────────────────────────────────
# Claude is tried first; Cursor CLI is reached only after Claude is exhausted.
# Uncomment the block below (and comment out PATH A above) for this behaviour.
#
# export THREADLINE_CURSOR_MODEL="composer-2.5"
# export THREADLINE_GATE="claude:claude-haiku-4-5,cursor:composer-2.5-fast"
# export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,cursor:composer-2.5"
# export THREADLINE_JUDGE="claude:claude-sonnet-4-6,cursor:composer-2.5"

# ── Optional: Claude → OpenAI → Cursor triple fallback ───────────────────────
# export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,openai:gpt-4o,cursor:composer-2.5"
# export THREADLINE_JUDGE="claude:claude-sonnet-4-6,openai:gpt-4o,cursor:composer-2.5"

echo "[threadline] LLM chains set to Cursor CLI (Claude bypassed):"
echo "  GATE    = $THREADLINE_GATE"
echo "  EXTRACT = $THREADLINE_EXTRACT"
echo "  JUDGE   = $THREADLINE_JUDGE"
echo "  MODEL   = $THREADLINE_CURSOR_MODEL"

if ! command -v cursor &>/dev/null; then
    echo "[threadline] WARNING: 'cursor' binary not found on PATH — install Cursor IDE first."
elif ! cursor agent status &>/dev/null 2>&1; then
    echo "[threadline] WARNING: cursor agent is not authenticated. Run: cursor agent login"
fi
