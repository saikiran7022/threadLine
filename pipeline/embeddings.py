"""
embeddings.py — stdlib-only text embedding with disk cache, mirroring the
provider/env-chain ethos of pipeline/llm.py.

`embed(texts)` returns one vector per input text. The provider is resolved
from THREADLINE_EMBED = "provider:model" (default "ollama:nomic-embed-text").

Providers:
  ollama — local, no key. POST {OLLAMA_HOST or http://localhost:11434}/api/embeddings
           with {"model": model, "prompt": text}, one call per text (the
           per-text /api/embeddings endpoint is the safest match for
           nomic-embed-text across ollama versions).
  openai — POST https://api.openai.com/v1/embeddings (or OPENAI_BASE_URL) with
           OPENAI_API_KEY, model default "text-embedding-3-small", input
           chunked into batches of _OPENAI_BATCH_SIZE per request to stay
           under the endpoint's inputs-per-request limit.

Disk cache `data/embeddings_cache.json` is keyed by
sha1(f"{provider}:{model}:{text}") so reruns/eval are cheap. The cache is
loaded lazily and flushed after each embed() call that produced new entries
(crash-safe — partial progress is never lost).

If the provider call fails (network down, no key, etc.) embed() raises
EmbeddingError with a clear message. Callers are responsible for catching
this and falling back to non-semantic behavior — embed() itself never
silently returns zero vectors.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import math
import os
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE_FILE = DATA / "embeddings_cache.json"

_DEFAULT_EMBED = "ollama:nomic-embed-text"
_DEFAULT_OPENAI_MODEL = "text-embedding-3-small"

# OpenAI's /v1/embeddings endpoint enforces a hard cap on inputs-per-request
# (documented max of 2048 array elements, plus a per-request token cap). Stay
# comfortably under that so a full ~11k-case corpus doesn't blow the limit on
# the very first cold-cache run.
_OPENAI_BATCH_SIZE = 512

# How often (in successfully-fetched vectors) embed() checkpoints the cache
# to disk during a single large provider call, so a hard kill (SIGKILL, OOM,
# container stop) mid-batch loses at most this many already-fetched vectors
# instead of the whole batch.
#
# _flush_cache() re-serializes and rewrites the ENTIRE in-memory cache dict
# on every call (not just the new entries), so the total flush I/O for a
# from-scratch backfill grows roughly with (corpus size / _FLUSH_EVERY) full
# rewrites of a growing dict -- effectively O(n^2) in the number of missing
# texts. A small checkpoint interval (the old value of 50) means an 11k-text
# cold-cache run triggers ~220 full-dict rewrites, which dominates total
# runtime well before the actual provider HTTP calls do. Raising this to 500
# cuts the number of full rewrites (and thus the quadratic overhead) by 10x
# while still bounding a hard-kill's worst-case lost progress to 500 vectors.
_FLUSH_EVERY = 500

_cache: dict[str, list[float]] | None = None


class EmbeddingError(RuntimeError):
    """Raised when the embedding provider cannot be reached or fails."""


# --------------------------------------------------------------------------- #
# Cache
# --------------------------------------------------------------------------- #


def _load_cache() -> dict[str, list[float]]:
    global _cache
    if _cache is not None:
        return _cache
    if CACHE_FILE.is_file():
        try:
            loaded = json.loads(CACHE_FILE.read_text())
        except (ValueError, OSError):
            loaded = None
        if isinstance(loaded, dict):
            _cache = loaded
        else:
            if loaded is not None:
                print(
                    f"[embeddings] {CACHE_FILE} did not contain a JSON object "
                    f"(got {type(loaded).__name__}); resetting cache"
                )
            _cache = {}
    else:
        _cache = {}
    return _cache


def _flush_cache() -> None:
    """Persist the in-memory cache to CACHE_FILE atomically.

    Writes to a temp file in the same directory then os.replace()s it into
    place — os.replace is atomic on POSIX and Windows, so a crash/kill mid
    -write (disk full, OOM, power loss) leaves the previous valid cache file
    completely untouched instead of a truncated/corrupt one.
    """
    if _cache is None:
        return
    DATA.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(DATA), prefix=CACHE_FILE.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w") as f:
            # Compact (no indent) on purpose: this file is machine-only (keyed
            # by sha1 hash, never hand-read/edited), and indent=1 pretty-prints
            # every float of every embedding vector onto its own line, adding
            # pure serialization/write overhead with zero readability benefit
            # for an ~11k-entry, 768-dim-vector cache.
            f.write(json.dumps(_cache))
        os.replace(tmp_name, CACHE_FILE)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _cache_key(provider: str, model: str, text: str) -> str:
    return hashlib.sha1(f"{provider}:{model}:{text}".encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# Chain resolution (mirrors llm.py's "provider:model" parsing)
# --------------------------------------------------------------------------- #


def _resolve_provider_model() -> tuple[str, str]:
    from pipeline.llm import _load_env_file
    _load_env_file()
    spec = os.environ.get("THREADLINE_EMBED", _DEFAULT_EMBED)
    provider, _, model = spec.partition(":")
    provider = provider.strip() or "ollama"
    model = model.strip()
    if not model:
        model = "nomic-embed-text" if provider == "ollama" else _DEFAULT_OPENAI_MODEL
    return provider, model


# --------------------------------------------------------------------------- #
# Provider adapters — each: (model, texts) -> list[list[float]]
# --------------------------------------------------------------------------- #


def _embed_ollama(
    model: str, texts: list[str], on_item=None
) -> list[list[float]]:
    """Local Ollama via HTTP — no key, no pip dep. One /api/embeddings call per text.

    If a request partway through the batch fails, the EmbeddingError raised
    carries a `.partial` attribute holding the vectors successfully fetched
    so far (in order, matching the leading slice of `texts`). Callers can use
    this to cache the partial progress instead of re-fetching the whole batch
    on retry.

    If `on_item` is given, it is called as `on_item(i, vec)` immediately
    after each vector is fetched (i is the index into `texts`), *before*
    moving on to the next request. This lets the caller (embed()) checkpoint
    the cache to disk at a bounded interval during the loop, so a hard kill
    (SIGKILL/OOM/container stop) mid-batch — not just a raised exception —
    loses at most a small window of progress instead of the whole batch.
    """
    from pipeline.llm import _load_env_file
    _load_env_file()
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    out: list[list[float]] = []
    for i, text in enumerate(texts):
        body = json.dumps({"model": model, "prompt": text}).encode()
        req = urllib.request.Request(
            f"{host}/api/embeddings", data=body,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
        except Exception as e:  # noqa: BLE001 — surface as EmbeddingError
            err = EmbeddingError(f"ollama embeddings request failed: {e}")
            err.partial = out
            raise err from e
        vec = data.get("embedding")
        if not isinstance(vec, list):
            err = EmbeddingError(f"ollama embeddings: unexpected response {data!r}")
            err.partial = out
            raise err from None
        vec = [float(x) for x in vec]
        out.append(vec)
        if on_item is not None:
            on_item(i, vec)
    return out


def _embed_openai(
    model: str, texts: list[str], on_item=None
) -> list[list[float]]:
    """OpenAI-compatible embeddings endpoint. OPENAI_API_KEY (+ OPENAI_BASE_URL).

    Chunks `texts` into batches of at most _OPENAI_BATCH_SIZE, issuing one
    POST per chunk and concatenating results in order — OpenAI's endpoint
    enforces a hard cap on inputs-per-request (documented max of 2048 array
    elements, plus a per-request token cap), so sending the whole ~11k-case
    corpus in one request would fail on any real-sized run.

    If a chunk partway through fails, the EmbeddingError raised carries a
    `.partial` attribute holding the vectors successfully fetched from
    completed chunks so far (in order, matching the leading slice of
    `texts`), mirroring _embed_ollama's retry-friendly behavior.

    If `on_item` is given, it is called as `on_item(i, vec)` for each vector
    as its chunk comes back (i is the index into `texts`), letting embed()
    checkpoint the cache to disk during the loop instead of only at the end.
    """
    from pipeline.llm import _load_env_file
    _load_env_file()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise EmbeddingError("openai: OPENAI_API_KEY not set")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    out: list[list[float]] = []
    for start in range(0, len(texts), _OPENAI_BATCH_SIZE):
        chunk = texts[start : start + _OPENAI_BATCH_SIZE]
        body = json.dumps({"model": model, "input": chunk}).encode()
        req = urllib.request.Request(
            f"{base_url}/embeddings", data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
        except Exception as e:  # noqa: BLE001 — surface as EmbeddingError
            err = EmbeddingError(f"openai embeddings request failed: {e}")
            err.partial = out
            raise err from e
        items = data.get("data")
        if not isinstance(items, list) or len(items) != len(chunk):
            err = EmbeddingError(
                f"openai embeddings: unexpected response shape {data!r}"
            )
            err.partial = out
            raise err from None
        # Preserve input order via the "index" field if present.
        items = sorted(items, key=lambda it: it.get("index", 0))
        for offset, it in enumerate(items):
            vec = it.get("embedding")
            if not isinstance(vec, list):
                err = EmbeddingError(
                    f"openai embeddings: missing embedding in {it!r}"
                )
                err.partial = out
                raise err from None
            vec = [float(x) for x in vec]
            out.append(vec)
            if on_item is not None:
                on_item(start + offset, vec)
    return out


_PROVIDERS = {
    "ollama": _embed_ollama,
    "openai": _embed_openai,
}


def _provider_accepts_on_item(fn) -> bool:
    """True if `fn` declares an `on_item` parameter (or **kwargs), so embed()
    can pass its periodic-flush callback through. Providers that fetch a
    whole batch in a single request (e.g. _embed_openai) have no incremental
    progress to report and simply omit the parameter — checked via
    introspection rather than a hard-coded provider list so test fakes that
    monkeypatch `_PROVIDERS` with a plain `(model, texts)` signature keep
    working unchanged."""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False
    return "on_item" in params or any(
        p.kind == p.VAR_KEYWORD for p in params.values()
    )


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def embed(texts: list[str]) -> list[list[float]]:
    """Return one embedding vector per input text, using the disk cache.

    Cache hits avoid any provider call. Misses are batched through a single
    call to the resolved provider, then the cache is flushed.

    Raises EmbeddingError if the provider call fails for any uncached text.
    Never returns zero vectors as a silent fallback — callers must catch
    EmbeddingError and degrade explicitly.
    """
    if not texts:
        return []

    provider, model = _resolve_provider_model()
    fn = _PROVIDERS.get(provider)
    if fn is None:
        raise EmbeddingError(f"embeddings: unknown provider {provider!r}")

    cache = _load_cache()
    keys = [_cache_key(provider, model, t) for t in texts]

    results: list[list[float] | None] = [cache.get(k) for k in keys]
    missing_idx = [i for i, v in enumerate(results) if v is None]

    if missing_idx:
        missing_texts = [texts[i] for i in missing_idx]

        def _on_item(i: int, vec: list[float]) -> None:
            # Checkpoint the cache to disk every _FLUSH_EVERY vectors instead
            # of only at the end of the whole (potentially ~11k-item) loop,
            # so a hard kill mid-batch loses at most a small window of
            # already-fetched progress rather than the entire batch.
            idx = missing_idx[i]
            results[idx] = vec
            cache[keys[idx]] = vec
            if (i + 1) % _FLUSH_EVERY == 0:
                _flush_cache()

        try:
            if _provider_accepts_on_item(fn):
                vectors = fn(model, missing_texts, on_item=_on_item)
            else:
                vectors = fn(model, missing_texts)
        except EmbeddingError as e:
            # Cache whatever the provider already fetched before failing, so a
            # retry after a transient blip doesn't re-fetch the whole batch.
            partial = getattr(e, "partial", None)
            if partial:
                for i, vec in zip(missing_idx, partial):
                    results[i] = vec
                    cache[keys[i]] = vec
                _flush_cache()
            raise
        if len(vectors) != len(missing_texts):
            raise EmbeddingError(
                f"embeddings: provider {provider!r} returned "
                f"{len(vectors)} vectors for {len(missing_texts)} texts"
            )
        for i, vec in zip(missing_idx, vectors):
            results[i] = vec
            cache[keys[i]] = vec
        _flush_cache()

    if any(r is None for r in results):
        raise EmbeddingError(
            "embeddings: internal error — missing vector(s) for some input "
            "text(s) after fetch; refusing to silently return a shorter list"
        )
    return results


def cosine(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two vectors, pure python.

    Returns 0.0 if either vector has zero norm (instead of dividing by zero).

    Raises ValueError if the vectors have different lengths: callers always
    compare vectors from the same embedding model/dimension, so a length
    mismatch signals an upstream bug (stale cache entry from a different
    model, mixed embedding runs, etc.) rather than something safe to mask by
    silently truncating to the shorter vector.
    """
    if not a or not b:
        return 0.0
    if len(a) != len(b):
        raise ValueError(f"cosine: vector length mismatch ({len(a)} vs {len(b)})")
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)
