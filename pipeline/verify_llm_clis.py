"""
verify_llm_clis.py — pre-flight CLI availability and auth checks.

Called by pipeline/run.py when --verify-llm-clis is passed or the env var
THREADLINE_VERIFY_CLIS=1 is set. Only checks providers that actually appear
in the resolved gate/extract/judge chains for the current configuration —
e.g. if your chains are all openai:*, no claude/codex/cursor check is run.

Auth checks per provider:
  claude  — if ANTHROPIC_API_KEY is set, key existence proves SDK auth.
            If not, the CLI path is used: checks binary on PATH via
            `claude --version`. Note: --version does not prove CLI auth;
            the first real API call will surface auth errors. Set
            ANTHROPIC_API_KEY to get SDK-level auth proof at verify time.
  codex   — checks binary on PATH and runs `codex --version` to confirm
            the binary is executable. OPENAI_API_KEY is *optional*: Codex
            CLI supports ChatGPT Plus subscription login as an alternative
            auth method; no API key is needed in that case. If the key is
            absent, subscription auth is assumed and any auth errors will
            surface on the first real codex exec call.
  cursor  — checks binary on PATH and runs `cursor agent status` which
            is the canonical auth check (returns non-zero when not logged in).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from typing import Callable

from .llm import resolve_chain


# --------------------------------------------------------------------------- #
# Chain introspection
# --------------------------------------------------------------------------- #

def _providers_in_use() -> set[str]:
    """Return the set of provider names in any resolved gate/extract/judge chain."""
    providers: set[str] = set()
    for role in ("gate", "extract", "judge"):
        for step in resolve_chain(role):
            provider, _, _ = step.partition(":")
            providers.add(provider)
    return providers


# --------------------------------------------------------------------------- #
# Per-provider check functions — each raises SystemExit on failure
# --------------------------------------------------------------------------- #

def _check_claude() -> None:
    """Verify claude provider: SDK key (preferred) or CLI binary."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        # SDK path — key existence is the auth credential; nothing more to check.
        return
    # CLI path: no key → must have `claude` binary on PATH.
    if not shutil.which("claude"):
        raise SystemExit(
            "[verify] claude: no ANTHROPIC_API_KEY set and 'claude' binary not found on PATH.\n"
            "  Option A (SDK): export ANTHROPIC_API_KEY=sk-ant-...\n"
            "  Option B (CLI): install the Claude CLI and ensure it is on PATH.\n"
            "  Docs: https://docs.anthropic.com/en/docs/claude-cli"
        )
    try:
        proc = subprocess.run(
            ["claude", "--version"], capture_output=True, text=True, timeout=10
        )
    except subprocess.TimeoutExpired:
        raise SystemExit("[verify] claude --version timed out after 10s")
    except OSError as e:
        raise SystemExit(
            f"[verify] 'claude --version' could not be executed: {e}\n"
            "  Binary found on PATH via shutil.which() but failed to run — "
            "check it is a valid, executable file."
        )
    if proc.returncode != 0:
        err = (proc.stderr.strip() or proc.stdout.strip())[:200]
        raise SystemExit(
            f"[verify] 'claude --version' exited {proc.returncode}: {err}\n"
            "  The binary is on PATH but may not be properly installed."
        )
    # Note: --version does not prove CLI auth. Auth errors surface on first real
    # call. Set ANTHROPIC_API_KEY to get SDK-level auth proof at verify time.


def _check_codex() -> None:
    """Verify codex provider: binary on PATH and binary runnable.

    OPENAI_API_KEY is *optional*. Codex CLI supports ChatGPT Plus subscription
    login as an alternative auth method — no API key is required in that case.
    If the key is set, API key auth is used; if absent, subscription-based auth
    (ChatGPT Plus) is assumed and codex exec will authenticate internally.
    Any auth errors will surface on the first real codex exec call.
    """
    if not shutil.which("codex"):
        raise SystemExit(
            "[verify] codex: 'codex' binary not found on PATH.\n"
            "  Fix: install Codex CLI — https://github.com/openai/codex\n"
            "       then ensure the binary is on PATH."
        )
    try:
        proc = subprocess.run(
            ["codex", "--version"], capture_output=True, text=True, timeout=10
        )
        if proc.returncode != 0:
            err = (proc.stderr.strip() or proc.stdout.strip())[:200]
            raise SystemExit(
                f"[verify] 'codex --version' exited {proc.returncode}: {err}\n"
                "  Binary found on PATH but may not be properly installed."
            )
    except subprocess.TimeoutExpired:
        raise SystemExit("[verify] codex --version timed out after 10s")
    except OSError as e:
        raise SystemExit(
            f"[verify] 'codex --version' could not be executed: {e}\n"
            "  Binary found on PATH via shutil.which() but failed to run — "
            "check it is a valid, executable file."
        )
    # Note: OPENAI_API_KEY is optional. Codex CLI can authenticate via ChatGPT
    # Plus subscription (no API key needed). Auth errors surface on first real
    # codex exec call, not here.


def _check_cursor() -> None:
    """Verify cursor provider: binary on PATH and 'cursor agent status' auth check."""
    if not shutil.which("cursor"):
        raise SystemExit(
            "[verify] cursor: 'cursor' binary not found on PATH.\n"
            "  Fix: install Cursor IDE ≥3.7 from https://cursor.com\n"
            "       and ensure the 'cursor' binary is on PATH."
        )
    try:
        proc = subprocess.run(
            ["cursor", "agent", "status"],
            capture_output=True, text=True, timeout=15,
        )
    except subprocess.TimeoutExpired:
        raise SystemExit("[verify] 'cursor agent status' timed out after 15s")
    except OSError as e:
        raise SystemExit(
            f"[verify] 'cursor agent status' could not be executed: {e}\n"
            "  Binary found on PATH via shutil.which() but failed to run — "
            "check it is a valid, executable file."
        )
    if proc.returncode != 0:
        out = (proc.stderr.strip() or proc.stdout.strip())[:200]
        raise SystemExit(
            f"[verify] cursor: not authenticated (cursor agent status exited {proc.returncode}): {out}\n"
            "  Fix: run 'cursor agent login'  — or set CURSOR_API_KEY."
        )


# Registry: only CLI-based providers need a check function. openai/gemini/ollama
# are SDK/HTTP — their credentials are validated by the first real API call.
_CLI_CHECKS: dict[str, Callable[[], None]] = {
    "claude": _check_claude,
    "codex": _check_codex,
    "cursor": _check_cursor,
}


# --------------------------------------------------------------------------- #
# Public entry point
# --------------------------------------------------------------------------- #

def verify_llm_clis() -> None:
    """Run pre-flight checks for all CLI providers in the current chains.

    Only providers with an entry in _CLI_CHECKS are verified; pure-SDK/HTTP
    providers (openai, gemini, ollama) are skipped. Raises SystemExit with an
    actionable message on the first failure so the user knows exactly what to fix
    before spending time on a long pipeline run.
    """
    print("[verify] Checking LLM CLI providers in current chains...")
    in_use = _providers_in_use()
    checked = 0
    for provider, check_fn in _CLI_CHECKS.items():
        if provider not in in_use:
            continue
        print(f"[verify]   {provider} ...", end=" ", flush=True)
        check_fn()
        print("ok")
        checked += 1

    if checked == 0:
        print("[verify] No CLI providers in current chains — skipping checks.")
    else:
        print(f"[verify] {checked} CLI provider(s) verified OK.")
