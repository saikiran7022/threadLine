"""
llm.py — provider-agnostic ask() with per-role failover chains.

A "role" (gate / extract / judge) resolves to an ordered CHAIN of
``provider:model`` steps. ask_role() tries each step in order; if one raises
(quota exhausted, network blip, provider down), it advances to the next. The
call only fails when every step in the chain has failed.

Chain resolution for a role, highest precedence first:
  1. env var  THREADLINE_<ROLE>   e.g. THREADLINE_GATE="ollama:llama3.1"
  2. pipeline/llm_config.json      {"gate": ["claude:claude-haiku-4-5", ...]}
  3. baked-in default              (all-Claude — today's behavior, no config)

A chain step is "provider:model". Providers:
  claude  — Anthropic. ANTHROPIC_API_KEY (SDK) else `claude -p` CLI (Pro/Max).
  openai  — OpenAI-compatible. OPENAI_API_KEY (+ optional OPENAI_BASE_URL,
            so OpenRouter / local servers / Codex-style endpoints work too).
  gemini  — Google. GOOGLE_API_KEY, google-genai package.
  ollama  — local, no key, no pip dep (HTTP to OLLAMA_HOST, default
            http://localhost:11434). Fully independent of any cloud quota.

Every provider takes (model, prompt, max_tokens) and returns stripped text, so
extract.py / correlate.py / ingest_cases.py only ever call ask_role(role, ...).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_ENV_LOADED = False

# Baked-in defaults: identical to the pre-failover pipeline.
_DEFAULT_CHAINS = {
    "gate": ["claude:claude-haiku-4-5"],
    "extract": ["claude:claude-sonnet-4-6"],
    "judge": ["claude:claude-sonnet-4-6"],
}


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
            _config_cache = json.loads(path.read_text())
        except (ValueError, OSError) as e:
            raise SystemExit(f"llm_config.json is invalid: {e}")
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
        return _norm_chain(env)
    cfg = _load_config()
    if role in cfg:
        return _norm_chain(cfg[role])
    if role in _DEFAULT_CHAINS:
        return list(_DEFAULT_CHAINS[role])
    raise SystemExit(f"no chain configured for role {role!r}")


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
    client = genai.Client()
    resp = client.models.generate_content(model=model, contents=prompt)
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


_PROVIDERS = {
    "claude": _claude,
    "openai": _openai,
    "gemini": _gemini,
    "ollama": _ollama,
}

# Substrings marking "out of quota" — don't burn retries, fail over at once.
_QUOTA_MARKERS = ("session limit", "usage limit", "rate limit", "quota",
                  "429", "insufficient_quota", "overloaded")


def _is_quota(msg: str) -> bool:
    m = msg.lower()
    return any(k in m for k in _QUOTA_MARKERS)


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
