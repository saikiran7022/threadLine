"""
llm.py — backend-agnostic ask() for the pipeline's LLM calls.

Backend selection order:
  1. ANTHROPIC_API_KEY set      -> anthropic SDK (Console API credits)
  2. `claude` CLI on PATH       -> `claude -p` headless mode (Pro/Max subscription)
  3. neither                    -> SystemExit (use --dry-run instead)

Both backends take the same (model, prompt, max_tokens) and return stripped text,
so extract.py and correlate.py don't care which one runs.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

_ENV_LOADED = False


def _load_env_file() -> None:
    """Load KEY=value lines from repo-root .env into os.environ (no dependency)."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True
    path = Path(__file__).resolve().parent.parent / ".env"
    if not path.is_file():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def _sdk_available() -> bool:
    _load_env_file()
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def _cli_available() -> bool:
    return shutil.which("claude") is not None


def backend() -> str:
    _load_env_file()
    if _sdk_available():
        return "sdk"
    if _cli_available():
        return "cli"
    raise SystemExit(
        "No LLM backend: set ANTHROPIC_API_KEY (SDK) or install Claude Code "
        "(`claude` CLI, uses your Pro/Max subscription) — or run with --dry-run"
    )


_sdk_client = None


def _ask_sdk(model: str, prompt: str, max_tokens: int) -> str:
    global _sdk_client
    if _sdk_client is None:
        import anthropic
        _sdk_client = anthropic.Anthropic()
    msg = _sdk_client.messages.create(
        model=model, max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()


def _ask_cli(model: str, prompt: str, max_tokens: int, retries: int = 3) -> str:
    # max_tokens not enforceable via CLI; prompts already demand terse output.
    # Transient failures (rate blips, brief unavailability) are retried with backoff.
    last_err = ""
    for attempt in range(retries):
        if attempt:
            delay = 10 * (2 ** (attempt - 1))  # 10s, 20s
            print(f"[llm] CLI retry {attempt}/{retries - 1} in {delay}s: {last_err[:120]}")
            time.sleep(delay)
        proc = subprocess.run(
            ["claude", "-p", "--model", model],
            input=prompt, capture_output=True, text=True, timeout=300,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
        last_err = (proc.stderr.strip() or proc.stdout.strip() or "no error output")
    raise RuntimeError(f"claude CLI failed after {retries} attempts: {last_err[:500]}")


def ask(model: str, prompt: str, max_tokens: int = 500) -> str:
    """Send a single-turn prompt, return the text reply."""
    if backend() == "sdk":
        return _ask_sdk(model, prompt, max_tokens)
    return _ask_cli(model, prompt, max_tokens)
