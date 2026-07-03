#!/usr/bin/env bash
# threadline_codex_plus_env.sh — switch ThreadLine pipeline to Codex CLI
# using ChatGPT Plus subscription auth (no OPENAI_API_KEY required).
#
# Usage:
#   source scripts/threadline_codex_plus_env.sh
#   python -m pipeline.run --judge --extract-limit 25
#
# Prerequisites:
#   1. `codex` binary on PATH (https://github.com/openai/codex)
#   2. Authenticated via ChatGPT Plus login (codex handles auth internally)
#      — no OPENAI_API_KEY needed.
#
# Available models (ChatGPT Plus):
#   gpt-5.5      — Frontier model; complex coding, research (overkill for pipeline)
#   gpt-5.4      — Strong model; everyday coding — used for extract / judge
#   gpt-5.4-mini — Fast / cheap model — used for gate triage
#
# To re-enable Claude: unset THREADLINE_GATE THREADLINE_EXTRACT THREADLINE_JUDGE
# (or start a fresh shell — env vars are not persisted to disk by this script).

# ── PATH A: Codex CLI only (ChatGPT Plus, recommended) ───────────────────
# gate  → gpt-5.4-mini (fast binary triage, cheap)
# extract → gpt-5.4   (structured JSON extraction)
# judge   → gpt-5.4   (relevance scoring)
export THREADLINE_GATE="codex:gpt-5.4-mini"
export THREADLINE_EXTRACT="codex:gpt-5.4"
export THREADLINE_JUDGE="codex:gpt-5.4"

# ── PATH B: Codex CLI + Cursor fallback ──────────────────────────────────
# If you also want Cursor as a last-resort backup after codex:
#
# export THREADLINE_GATE="codex:gpt-5.4-mini,cursor:composer-2.5-fast"
# export THREADLINE_EXTRACT="codex:gpt-5.4,cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="codex:gpt-5.4,cursor:claude-4.6-sonnet-medium-thinking"

# ── PATH C: Frontier model for high-quality single runs ──────────────────
# Use gpt-5.5 only when you need the best possible extraction quality:
#
# export THREADLINE_EXTRACT="codex:gpt-5.5"
# export THREADLINE_JUDGE="codex:gpt-5.5"

echo "[threadline] LLM chains set to Codex CLI / ChatGPT Plus (no API key needed):"
echo "  GATE    = $THREADLINE_GATE"
echo "  EXTRACT = $THREADLINE_EXTRACT"
echo "  JUDGE   = $THREADLINE_JUDGE"

if ! command -v codex &>/dev/null; then
    echo "[threadline] WARNING: 'codex' binary not found on PATH — install from https://github.com/openai/codex"
fi
