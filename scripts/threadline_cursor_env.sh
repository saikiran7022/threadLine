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
# Available models — CONFIRMED slugs from `cursor agent --list-models`.
# The model string MUST be an EXACT slug from that list (display name -> slug):
#
#   Display name              Cursor CLI slug                       Role fit
#   ------------              ---------------                       --------
#   GPT-5.4 Mini              gpt-5.4-mini-medium                   gate (fast/cheap)
#   Composer 2.5 Fast         composer-2.5-fast                     gate (fast/cheap)
#   Composer 2.5              composer-2.5                          general
#   Sonnet 4.6 1M             claude-4.6-sonnet-medium              extract
#   Sonnet 4.6 1M Thinking    claude-4.6-sonnet-medium-thinking     extract (reasoning)
#   Opus 4.8 1M               claude-opus-4-8-high                  judge
#   Opus 4.8 1M Thinking      claude-opus-4-8-thinking-high         judge (best reasoning)
#   Opus 4.7 1M High Thinking claude-opus-4-7-thinking-high         judge (alt)
#   GPT-5.5 1M                gpt-5.5-medium                        extract/judge
#   GPT-5.5 1M High           gpt-5.5-high                          judge
#   GPT-5.4 1M                gpt-5.4-medium                        extract/judge
#   GPT-5.4 1M High           gpt-5.4-high                          judge
#   Gemini 3.1 Pro            gemini-3.1-pro                        extract/judge
#
# NOTE: Cursor CLI `--list-models` exposes NO Haiku slug, and the old
# `sonnet-4.6` slug DOES NOT EXIST (use `claude-4.6-sonnet-medium[-thinking]`).
# For the cheap gate tier use `gpt-5.4-mini-medium` or `composer-2.5-fast`.
#
# Pick one PATH and uncomment it:

# ── PATH A: Research-quality Cursor config (ACTIVE) ──────────────────────────
# gate    → gpt-5.4-mini-medium                  (fast/cheap binary triage)
# extract → claude-4.6-sonnet-medium-thinking    (structured JSON, reasoning)
# judge   → claude-opus-4-8-thinking-high         (connects cases↔capabilities;
#                                                  strongest model — reasoning matters most)
export THREADLINE_CURSOR_MODEL="${THREADLINE_CURSOR_MODEL:-claude-4.6-sonnet-medium-thinking}"
export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"

# ── PATH A2: Max-power Cursor config (Opus everywhere reasoning matters) ──────
# Uncomment (and comment out PATH A above) for the highest-quality, slowest path.
#
# export THREADLINE_CURSOR_MODEL="claude-opus-4-8-thinking-high"
# export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
# export THREADLINE_EXTRACT="cursor:claude-opus-4-8-thinking-high"
# export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"

# ── PATH A3: GPT-only Cursor config (GPT-5 family) ───────────────────────────
# export THREADLINE_CURSOR_MODEL="gpt-5.5-medium"
# export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
# export THREADLINE_EXTRACT="cursor:gpt-5.5-medium"
# export THREADLINE_JUDGE="cursor:gpt-5.5-high"

# ── PATH B: Claude → Cursor fallback chain ────────────────────────────────────
# Claude is tried first; Cursor CLI is reached only after Claude is exhausted.
# Uncomment the block below (and comment out PATH A above) for this behaviour.
#
# export THREADLINE_CURSOR_MODEL="claude-4.6-sonnet-medium-thinking"
# export THREADLINE_GATE="claude:claude-haiku-4-5,cursor:gpt-5.4-mini-medium"
# export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="claude:claude-sonnet-4-6,cursor:claude-opus-4-8-thinking-high"

# ── Optional: Claude → OpenAI → Cursor triple fallback ───────────────────────
# export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,openai:gpt-4o,cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="claude:claude-sonnet-4-6,openai:gpt-4o,cursor:claude-opus-4-8-thinking-high"

# ── PATH C: Cursor with Anthropic-tier Claude models (Sonnet) ─────────────────
# Source scripts/threadline_cursor_claude_models.sh instead for full docs.
# Cursor has NO Haiku; gate uses gpt-5.4-mini-medium / composer-2.5-fast instead.
# Slug caveat: the Sonnet slug is `claude-4.6-sonnet-medium-thinking`
# (NOT the nonexistent `sonnet-4.6`).
#   Verify: cursor agent --list-models | grep -i sonnet
#
# export THREADLINE_GATE="cursor:composer-2.5-fast"
# export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="cursor:claude-4.6-sonnet-medium-thinking"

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
