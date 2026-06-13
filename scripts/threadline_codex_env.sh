#!/usr/bin/env bash
# threadline_codex_env.sh — switch ThreadLine pipeline to OpenAI / Codex CLI
#
# Usage:
#   source scripts/threadline_codex_env.sh
#   python -m pipeline.run --judge --extract-limit 25
#
# When to use this:
#   Anthropic / Claude API session limit or quota exhaustion. Sourcing this
#   file overrides all three role chains to use OpenAI directly (no Claude).
#
# Two paths — pick one:
#
# PATH A (recommended, no extra binary): openai provider
#   Uses OPENAI_API_KEY + OpenAI chat completions endpoint. Works immediately
#   as long as the openai Python package is installed (`pip install openai`).
#
# PATH B (Codex CLI): codex provider
#   Requires the `codex` binary on PATH (https://github.com/openai/codex) and
#   OPENAI_API_KEY. The codex provider uses `codex exec --sandbox read-only`.
#   Uncomment the CODEX PATH B block below and comment out PATH A.

# ── Set your OpenAI API key ───────────────────────────────────────────────
# Replace the placeholder or export OPENAI_API_KEY before sourcing this file.
# Do NOT commit a real key here — this file is tracked by git.
export OPENAI_API_KEY="${OPENAI_API_KEY:-YOUR_OPENAI_API_KEY_HERE}"

# ── PATH A: openai provider (default) ────────────────────────────────────
# gate  → gpt-4o-mini (cheap, fast triage)
# extract → gpt-4o (full JSON extraction)
# judge   → gpt-4o (relevance scoring)
export THREADLINE_GATE="openai:gpt-4o-mini"
export THREADLINE_EXTRACT="openai:gpt-4o"
export THREADLINE_JUDGE="openai:gpt-4o"

# ── PATH B: Codex CLI provider (ChatGPT Plus, no OPENAI_API_KEY needed) ──
# Uncomment the block below (and comment out PATH A above) if `codex` is on
# PATH and authenticated via ChatGPT Plus subscription login.
# Supported models: gpt-5.5 (frontier), gpt-5.4 (strong), gpt-5.4-mini (fast)
#
# export THREADLINE_GATE="codex:gpt-5.4-mini"
# export THREADLINE_EXTRACT="codex:gpt-5.4"
# export THREADLINE_JUDGE="codex:gpt-5.4"

# ── Optional: openai + codex fallback chain ───────────────────────────────
# If you want openai first with codex CLI as backup:
#
# export THREADLINE_EXTRACT="openai:gpt-4o,codex:gpt-5.4"
# export THREADLINE_JUDGE="openai:gpt-4o,codex:gpt-5.4"

echo "[threadline] LLM chains set to OpenAI (Claude bypassed):"
echo "  GATE    = $THREADLINE_GATE"
echo "  EXTRACT = $THREADLINE_EXTRACT"
echo "  JUDGE   = $THREADLINE_JUDGE"
if [ "$OPENAI_API_KEY" = "YOUR_OPENAI_API_KEY_HERE" ]; then
    echo "[threadline] WARNING: OPENAI_API_KEY is still the placeholder — set it before running."
fi
