#!/usr/bin/env bash
# switch.sh — switch ThreadLine LLM backend in one command
#
# Usage:  source scripts/switch.sh [profile]
#         source scripts/switch.sh list       — show all profiles + current
#         source scripts/switch.sh status     — print current chains
#
# Profiles:
#   claude       — Anthropic API / claude CLI  (default quality tier)
#   claude2      — second Claude account       (needs ANTHROPIC_API_KEY_2 in .env.profiles)
#   cursor       — Cursor CLI, Claude-tier models (Sonnet extract, Opus judge)
#   cursor2      — second Cursor account       (needs CURSOR_API_KEY_2 in .env.profiles)
#   codex        — Codex CLI via ChatGPT Plus  (no API key needed)
#   auto         — Claude → Cursor failover chain (tries Claude first)
#   reset        — unset all overrides (pipeline resolves from defaults)
#
# Multiple accounts:
#   Copy .env.profiles.example → .env.profiles (gitignored), fill in your keys.
#   Each profile that needs a separate key reads it from that file.

_SWITCH_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Load user's account keys if the file exists.
_PROFILES_FILE="$_SWITCH_ROOT/.env.profiles"
if [[ -f "$_PROFILES_FILE" ]]; then
    # shellcheck disable=SC1090
    source "$_PROFILES_FILE"
fi

_profile="${1:-list}"

_threadline_print_status() {
    echo "[threadline] active chains:"
    echo "  GATE    = ${THREADLINE_GATE:-(default: claude:claude-haiku-4-5)}"
    echo "  EXTRACT = ${THREADLINE_EXTRACT:-(default: claude:claude-sonnet-4-6)}"
    echo "  JUDGE   = ${THREADLINE_JUDGE:-(default: claude:claude-sonnet-4-6)}"
}

_threadline_list_profiles() {
    echo "[threadline] available profiles:"
    echo "  claude    — Anthropic API / claude CLI"
    echo "  claude2   — second Claude account (needs ANTHROPIC_API_KEY_2 in .env.profiles)"
    echo "  cursor    — Cursor CLI, Claude-tier models (Sonnet/Opus)"
    echo "  cursor2   — second Cursor account (needs CURSOR_API_KEY_2 in .env.profiles)"
    echo "  codex     — Codex CLI via ChatGPT Plus"
    echo "  auto      — Claude → Cursor failover"
    echo "  reset     — clear all overrides (revert to defaults)"
    echo ""
    _threadline_print_status
}

case "$_profile" in

  list|"")
    _threadline_list_profiles
    ;;

  status)
    _threadline_print_status
    ;;

  claude)
    unset THREADLINE_GATE THREADLINE_EXTRACT THREADLINE_JUDGE
    # If a first-account key is defined, activate it.
    if [[ -n "${ANTHROPIC_API_KEY_1:-}" ]]; then
        export ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY_1"
    fi
    export THREADLINE_GATE="claude:claude-haiku-4-5"
    export THREADLINE_EXTRACT="claude:claude-sonnet-4-6"
    export THREADLINE_JUDGE="claude:claude-sonnet-4-6"
    echo "[threadline] switched → claude (Anthropic API)"
    _threadline_print_status
    ;;

  claude2)
    if [[ -z "${ANTHROPIC_API_KEY_2:-}" ]]; then
        echo "[threadline] ERROR: ANTHROPIC_API_KEY_2 not set."
        echo "  Add it to .env.profiles (see .env.profiles.example)."
        return 1 2>/dev/null || exit 1
    fi
    export ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY_2"
    export THREADLINE_GATE="claude:claude-haiku-4-5"
    export THREADLINE_EXTRACT="claude:claude-sonnet-4-6"
    export THREADLINE_JUDGE="claude:claude-sonnet-4-6"
    echo "[threadline] switched → claude2 (second Anthropic account)"
    _threadline_print_status
    ;;

  cursor)
    # Use first Cursor account key if provided; otherwise fall back to current login.
    if [[ -n "${CURSOR_API_KEY_1:-}" ]]; then
        export CURSOR_API_KEY="$CURSOR_API_KEY_1"
    fi
    export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
    export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
    export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"
    echo "[threadline] switched → cursor (Cursor CLI, Claude-tier models)"
    _threadline_print_status
    if ! command -v cursor &>/dev/null; then
        echo "[threadline] WARNING: 'cursor' not on PATH"
    elif ! cursor agent status &>/dev/null 2>&1; then
        echo "[threadline] WARNING: not authenticated — run: cursor agent login"
    fi
    ;;

  cursor2)
    if [[ -z "${CURSOR_API_KEY_2:-}" ]]; then
        echo "[threadline] ERROR: CURSOR_API_KEY_2 not set."
        echo "  Add it to .env.profiles (see .env.profiles.example)."
        return 1 2>/dev/null || exit 1
    fi
    export CURSOR_API_KEY="$CURSOR_API_KEY_2"
    export THREADLINE_GATE="cursor:gpt-5.4-mini-medium"
    export THREADLINE_EXTRACT="cursor:claude-4.6-sonnet-medium-thinking"
    export THREADLINE_JUDGE="cursor:claude-opus-4-8-thinking-high"
    echo "[threadline] switched → cursor2 (second Cursor account)"
    _threadline_print_status
    ;;

  codex)
    export THREADLINE_GATE="codex:gpt-5.4-mini"
    export THREADLINE_EXTRACT="codex:gpt-5.4"
    export THREADLINE_JUDGE="codex:gpt-5.4"
    echo "[threadline] switched → codex (Codex CLI / ChatGPT Plus)"
    _threadline_print_status
    if ! command -v codex &>/dev/null; then
        echo "[threadline] WARNING: 'codex' not on PATH"
    fi
    ;;

  auto)
    # Claude first; fall back to Cursor if Claude is exhausted/rate-limited.
    if [[ -n "${CURSOR_API_KEY_1:-}" ]]; then
        export CURSOR_API_KEY="$CURSOR_API_KEY_1"
    fi
    export THREADLINE_GATE="claude:claude-haiku-4-5,cursor:gpt-5.4-mini-medium"
    export THREADLINE_EXTRACT="claude:claude-sonnet-4-6,cursor:claude-4.6-sonnet-medium-thinking"
    export THREADLINE_JUDGE="claude:claude-sonnet-4-6,cursor:claude-opus-4-8-thinking-high"
    echo "[threadline] switched → auto (Claude → Cursor failover)"
    _threadline_print_status
    ;;

  reset)
    unset THREADLINE_GATE THREADLINE_EXTRACT THREADLINE_JUDGE
    echo "[threadline] reset — all overrides cleared (pipeline uses baked-in defaults)"
    _threadline_print_status
    ;;

  *)
    echo "[threadline] unknown profile: '$_profile'"
    echo "  Run: source scripts/switch.sh list"
    return 1 2>/dev/null || exit 1
    ;;
esac

unset _profile _SWITCH_ROOT _PROFILES_FILE
