#!/usr/bin/env bash
# threadline_cursor_claude_models.sh — Cursor CLI with Anthropic-tier Claude models
#
# Usage:
#   source scripts/threadline_cursor_claude_models.sh
#   python -m pipeline.run --judge --extract-limit 25
#
# When to use this:
#   You want the same logical model tier as the Anthropic defaults
#   (Haiku for cheap gate triage, Sonnet for extract/judge) but routed
#   through the Cursor CLI instead of the Anthropic API.
#   Useful when ANTHROPIC_API_KEY is exhausted/unavailable and you have
#   an authenticated Cursor IDE ≥3.7 account.
#
# Prerequisites:
#   1. `cursor` binary on PATH  (Cursor IDE ≥3.7)
#   2. Run `cursor agent login` once to authenticate (or set CURSOR_API_KEY)
#   3. `cursor agent status` to verify auth before running the pipeline
#   4. Verify available model slugs: cursor agent --list-models | grep -i sonnet
#
# ── Model slug caveat (CONFIRMED against `cursor agent --list-models`) ────────
# Cursor uses its OWN slug format, NOT the Anthropic API names. The old
# `sonnet-4.6` slug DOES NOT EXIST and will fail — use the long-form slugs:
#
#   Anthropic API name      Cursor CLI slug                       Notes
#   ------------------      ---------------                       ------
#   claude-sonnet-4-6       claude-4.6-sonnet-medium              Sonnet 4.6 (extract)
#                           claude-4.6-sonnet-medium-thinking     Sonnet 4.6 Thinking
#   (top research tier)     claude-opus-4-8-thinking-high         Opus 4.8 Thinking (judge)
#   claude-haiku-4-5        (no equivalent)                       Cursor CLI has NO Haiku
#                                                                 slug; use gpt-5.4-mini-medium
#                                                                 or composer-2.5-fast for gate
#
# Always check the canonical list first:
#   cursor agent --list-models | grep -iE 'sonnet|opus'
#
# ── PATH A: Research-quality Claude-tier via Cursor (ACTIVE) ──────────────────
# gate    → gpt-5.4-mini-medium                (fast/cheap triage; Haiku substitute)
# extract → claude-4.6-sonnet-medium-thinking  (Sonnet 4.6 Thinking — matches extract default)
# judge   → claude-opus-4-8-thinking-high      (Opus 4.8 Thinking — strongest reasoning,
#                                               connects cases↔capabilities)
export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"

# ── PATH B: Sonnet 4.6 for ALL roles (uniform Claude quality) ─────────────────
# Uncomment and comment PATH A above to use Sonnet for every role.
#
# export THREADLINE_GATE="cursor:claude-4.6-sonnet-medium"
# export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="cursor:claude-4.6-sonnet-medium-thinking"

# ── PATH C: Anthropic → Cursor failover (keeps Claude-first) ──────────────────
# Claude is tried first; Cursor reached only after Claude is exhausted.
# Uncomment (and comment out PATH A/B above) for this hybrid behaviour.
#
# export THREADLINE_GATE="claude:claude-haiku-4-5,cursor:gpt-5.4-mini-medium"
# export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,cursor:claude-4.6-sonnet-medium-thinking"
# export THREADLINE_JUDGE="claude:claude-sonnet-4-6,cursor:claude-opus-4-8-thinking-high"

echo "[threadline] LLM chains set to Cursor CLI (Claude-tier models):"
echo "  GATE    = $THREADLINE_GATE"
echo "  EXTRACT = $THREADLINE_EXTRACT"
echo "  JUDGE   = $THREADLINE_JUDGE"
echo ""
echo "[threadline] NOTE: Cursor CLI has no Haiku slug. Gate uses gpt-5.4-mini-medium (PATH A)."
echo "  To verify slug availability: cursor agent --list-models | grep -iE 'sonnet|opus'"

if ! command -v cursor &>/dev/null; then
    echo "[threadline] WARNING: 'cursor' binary not found on PATH — install Cursor IDE first."
elif ! cursor agent status &>/dev/null 2>&1; then
    echo "[threadline] WARNING: cursor agent is not authenticated. Run: cursor agent login"
fi
