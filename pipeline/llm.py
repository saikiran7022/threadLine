"""
llm.py — provider-agnostic ask() with per-role failover chains.

A "role" (gate / extract / judge) resolves to an ordered CHAIN of
``provider:model`` steps. ask_role() tries each step in order; if one raises
(quota exhausted, network blip, provider down), it advances to the next. The
call only fails when every step in the chain has failed.

Chain resolution for a role, highest precedence first:
  1. env var  THREADLINE_<ROLE>   e.g. THREADLINE_GATE="ollama:llama3.1"
  2. pipeline/llm_config.json      {"gate": ["claude:claude-haiku-4-5", ...]}
  3. baked-in default              (Claude primary; codex/cursor appended when
                                   binaries are found on PATH via shutil.which)

A chain step is "provider:model". Providers:
  claude  — Anthropic. ANTHROPIC_API_KEY (SDK) else `claude -p` CLI (Pro/Max).
  openai  — OpenAI-compatible. OPENAI_API_KEY (+ optional OPENAI_BASE_URL,
            so OpenRouter / local servers / Codex-style endpoints work too).
  gemini  — Google. GOOGLE_API_KEY, google-genai package.
  ollama  — local, no key, no pip dep (HTTP to OLLAMA_HOST, default
            http://localhost:11434). Fully independent of any cloud quota.
  codex   — OpenAI Codex CLI. `codex exec` non-interactive mode. Requires
            `codex` binary on PATH. OPENAI_API_KEY is optional — Codex CLI
            also supports ChatGPT Plus subscription login as auth. Model
            resolution per role: THREADLINE_CODEX_<ROLE>_MODEL >
            THREADLINE_CODEX_MODEL > per-role defaults (gate=gpt-5.4-mini,
            extract/judge=gpt-5.4). Output is captured via
            --output-last-message for clean, JSON-parseable text.
  cursor  — Cursor agent CLI. `cursor agent --print` headless mode. Requires
            `cursor` binary on PATH (Cursor IDE ≥3.7) and authentication
            (CURSOR_API_KEY env var or prior `cursor agent login`). Model via
            THREADLINE_CURSOR_MODEL env (default composer-2.5-fast).

Every provider takes (model, prompt, max_tokens) and returns stripped text, so
extract.py / correlate.py / ingest_cases.py only ever call ask_role(role, ...).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_ENV_LOADED = False

# Base baked-in defaults (Claude-only). _default_chain() appends codex and/or
# cursor fallbacks when their binaries are available on PATH at call time.
_BASE_CHAINS: dict[str, list[str]] = {
    "gate": ["claude:claude-haiku-4-5"],
    "extract": ["claude:claude-sonnet-4-6"],
    "judge": ["claude:claude-sonnet-4-6"],
}

_CODEX_DEFAULT_MODEL = "gpt-5.4"
_CURSOR_DEFAULT_MODEL = "composer-2.5-fast"

# Per-role codex model defaults (ChatGPT Plus supported models).
# gpt-5.4-mini is fast/cheap for binary gate triage; gpt-5.4 for heavier roles.
_CODEX_ROLE_DEFAULTS: dict[str, str] = {
    "gate": "gpt-5.4-mini",
    "extract": "gpt-5.4",
    "judge": "gpt-5.4",
}


def _codex_model_for_role(role: str) -> str:
    """Resolve the codex model for a role.

    Precedence:
      1. THREADLINE_CODEX_<ROLE>_MODEL  (e.g. THREADLINE_CODEX_GATE_MODEL)
      2. THREADLINE_CODEX_MODEL         (global override)
      3. per-role baked-in default      (gpt-5.4-mini for gate, gpt-5.4 otherwise)
    """
    role_env = os.environ.get(f"THREADLINE_CODEX_{role.upper()}_MODEL")
    if role_env:
        return role_env
    global_env = os.environ.get("THREADLINE_CODEX_MODEL")
    if global_env:
        return global_env
    return _CODEX_ROLE_DEFAULTS.get(role, _CODEX_DEFAULT_MODEL)


def _default_chain(role: str) -> list[str]:
    """Return the baked-in chain for *role*, appending codex/cursor steps when
    those binaries are present on PATH (checked at call time so tests can
    mock shutil.which without reloading the module)."""
    chain = list(_BASE_CHAINS[role])
    if shutil.which("codex"):
        chain.append(f"codex:{_codex_model_for_role(role)}")
    if shutil.which("cursor"):
        cursor_model = os.environ.get("THREADLINE_CURSOR_MODEL", _CURSOR_DEFAULT_MODEL)
        chain.append(f"cursor:{cursor_model}")
    return chain


def _load_env_file() -> None:
    """Load KEY=value lines from repo-root .env into os.environ (no dependency)."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True
    path = _ROOT / ".env"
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


# --------------------------------------------------------------------------- #
# Chain resolution
# --------------------------------------------------------------------------- #

_config_cache = None


def _load_config() -> dict:
    global _config_cache
    if _config_cache is not None:
        return _config_cache
    path = _ROOT / "pipeline" / "llm_config.json"
    if path.is_file():
        try:
            parsed = json.loads(path.read_text())
        except (ValueError, OSError) as e:
            raise SystemExit(f"llm_config.json is invalid: {e}")
        if not isinstance(parsed, dict):
            raise SystemExit(
                f"llm_config.json is invalid: expected a JSON object, "
                f"got {type(parsed).__name__}"
            )
        _config_cache = parsed
    else:
        _config_cache = {}
    return _config_cache


def _norm_chain(spec) -> list[str]:
    """Accept a list ['p:m', ...] or a comma string 'p:m,p:m' -> list of steps."""
    if isinstance(spec, str):
        spec = spec.split(",")
    out = []
    for step in spec:
        step = step.strip()
        if not step:
            continue
        if ":" not in step:
            raise SystemExit(f"bad chain step {step!r} (want 'provider:model')")
        out.append(step)
    return out


def resolve_chain(role: str) -> list[str]:
    """Ordered list of 'provider:model' steps for a role."""
    _load_env_file()
    env = os.environ.get(f"THREADLINE_{role.upper()}")
    if env:
        chain = _norm_chain(env)
        _require_nonempty_chain(chain, role, f"THREADLINE_{role.upper()}", env)
        return chain
    cfg = _load_config()
    if role in cfg:
        chain = _norm_chain(cfg[role])
        _require_nonempty_chain(chain, role, "llm_config.json", cfg[role])
        return chain
    if role in _BASE_CHAINS:
        return _default_chain(role)
    raise SystemExit(f"no chain configured for role {role!r}")


def _require_nonempty_chain(chain: list[str], role: str, source: str, raw) -> None:
    """Guard against a spec that parses to an empty list of steps.

    A value like ',' or ' ' (a plausible copy-paste/typo in a shell export,
    e.g. THREADLINE_GATE=",") splits into all-blank segments, every one of
    which is skipped by _norm_chain()'s `if not step: continue` filter,
    yielding []. Left unchecked, ask_role() would then loop zero times over
    an empty chain, `errors` would stay empty, and the eventual failure would
    be the opaque `RuntimeError("all providers failed for role 'gate': ")` --
    no indication of what's actually misconfigured. Fail fast here instead,
    at the same SystemExit-on-misconfiguration point as the other chain
    validation in this module.
    """
    if chain:
        return
    raise SystemExit(
        f"chain for role {role!r} resolved to an empty list (from {source} = "
        f"{raw!r}) — check THREADLINE_{role.upper()} / llm_config.json for a "
        f"stray comma or all-blank value"
    )


# --------------------------------------------------------------------------- #
# Provider adapters — each: (model, prompt, max_tokens) -> str
# --------------------------------------------------------------------------- #

_sdk_client = None


def _claude(model: str, prompt: str, max_tokens: int) -> str:
    """Anthropic: SDK if ANTHROPIC_API_KEY set, else `claude -p` CLI."""
    _load_env_file()
    if os.environ.get("ANTHROPIC_API_KEY"):
        global _sdk_client
        if _sdk_client is None:
            import anthropic
            _sdk_client = anthropic.Anthropic()
        msg = _sdk_client.messages.create(
            model=model, max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(
            b.text for b in msg.content if getattr(b, "type", "") == "text"
        ).strip()
    if shutil.which("claude") is None:
        raise RuntimeError("claude: no ANTHROPIC_API_KEY and no `claude` CLI on PATH")
    proc = subprocess.run(
        ["claude", "-p", "--model", model],
        input=prompt, capture_output=True, text=True, timeout=300,
    )
    if proc.returncode != 0:
        err = (proc.stderr.strip() or proc.stdout.strip() or "no error output")
        raise RuntimeError(f"claude CLI failed: {err[:300]}")
    return proc.stdout.strip()


def _openai(model: str, prompt: str, max_tokens: int) -> str:
    """OpenAI-compatible chat completions. OPENAI_API_KEY (+ OPENAI_BASE_URL)."""
    _load_env_file()
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("openai: OPENAI_API_KEY not set")
    from openai import OpenAI  # honors OPENAI_BASE_URL env automatically
    client = OpenAI()
    resp = client.chat.completions.create(
        model=model, max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return (resp.choices[0].message.content or "").strip()


def _gemini(model: str, prompt: str, max_tokens: int) -> str:
    """Google Gemini. GOOGLE_API_KEY, google-genai package."""
    _load_env_file()
    if not os.environ.get("GOOGLE_API_KEY"):
        raise RuntimeError("gemini: GOOGLE_API_KEY not set")
    from google import genai
    from google.genai import types as genai_types
    client = genai.Client()
    resp = client.models.generate_content(
        model=model, contents=prompt,
        config=genai_types.GenerateContentConfig(max_output_tokens=max_tokens),
    )
    return (resp.text or "").strip()


def _ollama(model: str, prompt: str, max_tokens: int) -> str:
    """Local Ollama via HTTP — no key, no pip dep. OLLAMA_HOST overrides host."""
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    body = json.dumps({
        "model": model, "prompt": prompt, "stream": False,
        "options": {"num_predict": max_tokens},
    }).encode()
    req = urllib.request.Request(
        f"{host}/api/generate", data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    return (data.get("response") or "").strip()


def _codex(model: str, prompt: str, max_tokens: int) -> str:
    """OpenAI Codex CLI: `codex exec` non-interactive mode.

    Requires `codex` binary on PATH (https://github.com/openai/codex).
    OPENAI_API_KEY is optional — Codex CLI also supports ChatGPT Plus
    subscription login; if the key is absent, subscription auth is used.

    Model resolution: argument -> THREADLINE_CODEX_<ROLE>_MODEL -> THREADLINE_CODEX_MODEL -> gpt-5.4.
    The model is forwarded via both --model flag and OPENAI_MODEL env var so
    either mechanism supported by the installed binary version is used.

    Output is captured via --output-last-message to a temp file, bypassing
    any TUI progress lines that codex exec may emit to stdout, ensuring the
    return value is always plain text suitable for JSON parsing by consumers.

    Sandbox/approval posture: `--sandbox read-only --ask-for-approval never`
    runs the session non-interactively with filesystem writes and shell
    execution blocked and no approval prompts to hang on. Do NOT combine
    `--sandbox`/`--ask-for-approval` with `--dangerously-bypass-approvals-and-
    sandbox` — that flag disables sandboxing and approval gating entirely and
    contradicts (or is rejected alongside) the read-only sandbox flags above.

    NOTE: `max_tokens` is accepted only for interface parity with the other
    `_PROVIDERS` adapters (all of which take `(model, prompt, max_tokens)`).
    `codex exec` has no CLI flag or env var to cap output length, so it is
    NOT enforced here — output length is whatever the installed codex CLI's
    own default behavior produces. Callers relying on max_tokens to bound
    JSON output size (extract.py/correlate.py) should be aware that failover
    to `codex:` does not honor that bound.
    """
    _load_env_file()
    if shutil.which("codex") is None:
        raise RuntimeError("codex: `codex` binary not found on PATH")

    effective_model = model or os.environ.get("THREADLINE_CODEX_MODEL", _CODEX_DEFAULT_MODEL)

    fd, out_path = tempfile.mkstemp(suffix=".txt", prefix="threadline_codex_")
    os.close(fd)
    try:
        cmd = [
            "codex", "exec",
            "--sandbox", "read-only",
            "--ask-for-approval", "never",
            "--ephemeral",
            "--output-last-message", out_path,
            "--model", effective_model,
            "-",  # read prompt from stdin
        ]
        # Also pass via env var for codex versions that resolve model there.
        env = {**os.environ, "OPENAI_MODEL": effective_model}
        proc = subprocess.run(
            cmd, input=prompt, capture_output=True, text=True,
            timeout=300, env=env,
        )
        if proc.returncode != 0:
            err = proc.stderr.strip() or proc.stdout.strip() or "no error output"
            raise RuntimeError(f"codex exec failed ({proc.returncode}): {err[:300]}")
        # Prefer output file; fall back to stdout if file is empty.
        out = Path(out_path).read_text().strip()
        if not out:
            out = proc.stdout.strip()
        if not out:
            raise RuntimeError("codex exec: no output received")
        return out
    finally:
        try:
            os.unlink(out_path)
        except OSError:
            pass


def _cursor(model: str, prompt: str, max_tokens: int) -> str:
    """Cursor agent CLI: `cursor agent --print` headless mode.

    Requires `cursor` binary on PATH (Cursor IDE ≥3.7, https://cursor.com)
    and authentication via CURSOR_API_KEY env var or a prior interactive
    `cursor agent login`.

    Model resolution: argument -> THREADLINE_CURSOR_MODEL env ->
    composer-2.5-fast.  The --trust flag suppresses workspace-trust prompts
    so the command runs without user interaction.  Output is plain text
    (--output-format text), keeping it safe for JSON downstream.

    NOTE: `max_tokens` is accepted only for interface parity with the other
    `_PROVIDERS` adapters (all of which take `(model, prompt, max_tokens)`).
    `cursor agent --print` has no CLI flag to cap output length, so it is
    NOT enforced here — output length is whatever the installed cursor CLI's
    own default behavior produces. Callers relying on max_tokens to bound
    JSON output size (extract.py/correlate.py) should be aware that failover
    to `cursor:` does not honor that bound.
    """
    _load_env_file()
    if shutil.which("cursor") is None:
        raise RuntimeError("cursor: `cursor` binary not found on PATH")

    effective_model = model or os.environ.get("THREADLINE_CURSOR_MODEL", _CURSOR_DEFAULT_MODEL)

    cmd = [
        "cursor", "agent",
        "--print",
        "--output-format", "text",
        "--trust",
        "--model", effective_model,
        prompt,
    ]
    proc = subprocess.run(
        cmd, capture_output=True, text=True, timeout=300,
    )
    if proc.returncode != 0:
        err = proc.stderr.strip() or proc.stdout.strip() or "no error output"
        raise RuntimeError(f"cursor agent failed ({proc.returncode}): {err[:300]}")
    out = proc.stdout.strip()
    if not out:
        raise RuntimeError("cursor agent: no output received")
    return out


_PROVIDERS = {
    "claude": _claude,
    "openai": _openai,
    "gemini": _gemini,
    "ollama": _ollama,
    "codex": _codex,
    "cursor": _cursor,
}

# Substrings marking "out of quota" — don't burn retries, fail over at once.
# "429" is matched separately (see _is_quota) as an HTTP-status-like token
# with word boundaries, so an unrelated number containing "429" (a timeout in
# ms, a trace/request id, etc.) doesn't false-positive into a quota error.
_QUOTA_MARKERS = ("session limit", "usage limit", "rate limit", "quota",
                  "insufficient_quota", "overloaded")

_QUOTA_429_RE = re.compile(r"(?<!\d)429(?!\d)")


def _is_quota(msg: str) -> bool:
    m = msg.lower()
    if any(k in m for k in _QUOTA_MARKERS):
        return True
    return bool(_QUOTA_429_RE.search(m))


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def ask_role(role: str, prompt: str, max_tokens: int = 500, retries: int = 3) -> str:
    """Run a role's failover chain. Try each provider:model; advance on error.

    Within a single step, transient failures are retried (10s, 20s backoff)
    before giving up on that step and moving to the next chain link.
    """
    chain = resolve_chain(role)
    errors = []
    for step in chain:
        provider, _, model = step.partition(":")
        fn = _PROVIDERS.get(provider)
        if fn is None:
            errors.append(f"{step}: unknown provider {provider!r}")
            continue
        last = ""
        for attempt in range(retries):
            if attempt:
                delay = 10 * (2 ** (attempt - 1))  # 10s, 20s
                print(f"[llm] {step} retry {attempt}/{retries - 1} in {delay}s: {last[:120]}")
                time.sleep(delay)
            try:
                return fn(model, prompt, max_tokens)
            except Exception as e:  # noqa: BLE001 — failover catches everything
                last = f"{type(e).__name__}: {e}"
                if _is_quota(last):
                    print(f"[llm] {step} out of quota, failing over now")
                    break  # don't retry a quota error; jump to next chain step
        errors.append(f"{step}: {last[:200]}")
        print(f"[llm] step exhausted, failing over from {step} (role={role})")
    raise RuntimeError(
        f"all providers failed for role {role!r}: " + " | ".join(errors)
    )


def ask(model: str, prompt: str, max_tokens: int = 500) -> str:
    """Legacy single-shot helper — Claude only, no failover.

    Kept for backward compatibility. New code should call ask_role().
    """
    return _claude(model, prompt, max_tokens)


def backend() -> str:
    """Report the claude backend in use (sdk/cli) — for diagnostics/logging."""
    _load_env_file()
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "sdk"
    if shutil.which("claude") is not None:
        return "cli"
    return "none"
