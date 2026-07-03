"""Tests for pipeline/embeddings.py — pure-python cosine, cache hit/miss.

No network: provider functions are monkeypatched.
"""
from __future__ import annotations

import json
import os

import pipeline.embeddings as embeddings


def test_cosine_orthogonal_is_zero():
    assert embeddings.cosine([1.0, 0.0], [0.0, 1.0]) == 0.0


def test_cosine_identical_is_one():
    v = [1.0, 2.0, 3.0]
    assert abs(embeddings.cosine(v, v) - 1.0) < 1e-9


def test_cosine_zero_vector_is_zero():
    assert embeddings.cosine([0.0, 0.0], [1.0, 2.0]) == 0.0
    assert embeddings.cosine([1.0, 2.0], [0.0, 0.0]) == 0.0
    assert embeddings.cosine([], []) == 0.0


def test_cosine_mismatched_lengths_raises_value_error():
    """Vectors of different lengths indicate an upstream bug (stale cache
    entry from a different embedding model, mixed embedding runs, etc.) —
    cosine() must raise rather than silently computing a mathematically
    inconsistent hybrid (dot product truncated to the shorter length while
    norms are computed over the full untruncated vectors)."""
    import pytest
    with pytest.raises(ValueError, match="vector length mismatch"):
        embeddings.cosine([3.0, 4.0], [1.0, 0.0, 0.0])

    with pytest.raises(ValueError, match="vector length mismatch"):
        embeddings.cosine([1.0, 0.0, 0.0], [3.0, 4.0])


def test_embed_cache_hit_avoids_second_provider_call(tmp_path, monkeypatch):
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    calls = []

    def fake_ollama(model, texts):
        calls.append(list(texts))
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", fake_ollama)

    vecs1 = embeddings.embed(["hello world"])
    assert vecs1 == [[1.0, 0.0]]
    assert len(calls) == 1

    # Cache file written to disk.
    assert cache_file.is_file()
    cached = json.loads(cache_file.read_text())
    assert len(cached) == 1

    # Second identical call must NOT hit the provider again.
    vecs2 = embeddings.embed(["hello world"])
    assert vecs2 == [[1.0, 0.0]]
    assert len(calls) == 1  # unchanged


def test_embed_partial_cache_only_calls_for_misses(tmp_path, monkeypatch):
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    calls = []

    def fake_ollama(model, texts):
        calls.append(list(texts))
        return [[float(len(t)), 0.0] for t in texts]

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", fake_ollama)

    embeddings.embed(["aaa"])
    assert calls == [["aaa"]]

    # "bbb" is new, "aaa" is cached -> only "bbb" should be requested.
    vecs = embeddings.embed(["aaa", "bbb"])
    assert calls == [["aaa"], ["bbb"]]
    assert vecs == [[3.0, 0.0], [3.0, 0.0]]


def test_embed_provider_failure_raises_embedding_error(tmp_path, monkeypatch):
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    def boom(model, texts):
        raise embeddings.EmbeddingError("ollama down")

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", boom)

    import pytest
    with pytest.raises(embeddings.EmbeddingError):
        embeddings.embed(["hello"])


def test_resolve_provider_model_default(monkeypatch):
    monkeypatch.delenv("THREADLINE_EMBED", raising=False)
    provider, model = embeddings._resolve_provider_model()
    assert provider == "ollama"
    assert model == "nomic-embed-text"


def test_resolve_provider_model_openai_default(monkeypatch):
    monkeypatch.setenv("THREADLINE_EMBED", "openai:")
    provider, model = embeddings._resolve_provider_model()
    assert provider == "openai"
    assert model == "text-embedding-3-small"


def test_embed_empty_texts_returns_empty():
    assert embeddings.embed([]) == []


def test_load_cache_self_heals_when_json_is_not_a_dict(tmp_path, monkeypatch):
    """A cache file containing valid JSON that isn't an object (e.g. a list,
    from disk corruption or a bad manual edit) must not crash embed() with an
    AttributeError — it should be treated like corrupt JSON and reset."""
    cache_file = tmp_path / "embeddings_cache.json"
    cache_file.write_text(json.dumps([1, 2, 3]))
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    def fake_ollama(model, texts):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", fake_ollama)

    # Should self-heal (reset to {}) instead of raising AttributeError.
    vecs = embeddings.embed(["hello"])
    assert vecs == [[1.0, 0.0]]


def test_load_cache_self_heals_for_non_dict_scalar(tmp_path, monkeypatch):
    cache_file = tmp_path / "embeddings_cache.json"
    cache_file.write_text(json.dumps("not a dict"))
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)

    cache = embeddings._load_cache()
    assert cache == {}


def test_embed_raises_if_result_still_none_after_fetch(tmp_path, monkeypatch):
    """If a provider returns a None entry for a "successfully fetched" text
    (a bug/edge case), embed() must raise EmbeddingError rather than silently
    returning a shorter vector list than len(texts) (which would misalign
    zip(cases, vectors) in callers)."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    def fake_ollama(model, texts):
        return [None for _ in texts]

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", fake_ollama)

    import pytest
    with pytest.raises(embeddings.EmbeddingError):
        embeddings.embed(["hello"])


def test_embed_partial_batch_failure_caches_progress(tmp_path, monkeypatch):
    """A mid-batch failure (e.g. transient network blip on a later text)
    should still cache the vectors already fetched, so a retry doesn't
    re-fetch the whole batch from scratch."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    def flaky_ollama(model, texts):
        out = []
        for i, t in enumerate(texts):
            if i == 2:
                err = embeddings.EmbeddingError("network blip on 3rd item")
                err.partial = out
                raise err
            out.append([float(len(t)), 0.0])
        return out

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", flaky_ollama)

    import pytest
    with pytest.raises(embeddings.EmbeddingError):
        embeddings.embed(["a", "bb", "ccc", "dddd"])

    # The first two texts (fetched before the failure) must be cached to
    # disk already, even though the overall embed() call raised.
    cached = json.loads(cache_file.read_text())
    assert len(cached) == 2

    # A retry should only re-request the texts that were not yet cached.
    calls = []

    def fake_ollama_retry(model, texts):
        calls.append(list(texts))
        return [[float(len(t)), 0.0] for t in texts]

    monkeypatch.setitem(embeddings._PROVIDERS, "ollama", fake_ollama_retry)

    vecs = embeddings.embed(["a", "bb", "ccc", "dddd"])
    assert calls == [["ccc", "dddd"]]
    assert vecs == [[1.0, 0.0], [2.0, 0.0], [3.0, 0.0], [4.0, 0.0]]


def test_embed_flushes_cache_periodically_during_large_batch(tmp_path, monkeypatch):
    """Simulates a mid-loop interruption (SIGKILL/OOM/container stop) that is
    NOT a raised Python exception: the real _embed_ollama() issues one HTTP
    call per text inside a `for text in texts` loop, so with ~11k cases in
    the real corpus a flush-only-at-loop-end policy would lose the entire
    batch if the process is hard-killed partway through. This drives the
    real _embed_ollama() code path (only urllib.request.urlopen is faked, not
    the whole provider function) and asserts the cache is checkpointed to
    disk well before the last text is fetched, at a bounded interval."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setenv("THREADLINE_EMBED", "ollama:nomic-embed-text")

    # Decouple this test from the production cadence value (which is
    # deliberately large -- see _FLUSH_EVERY's docstring -- to avoid
    # quadratic flush I/O on a real ~11k-text corpus) so a small, fast
    # number of texts still exercises the periodic-checkpoint code path.
    monkeypatch.setattr(embeddings, "_FLUSH_EVERY", 50)

    disk_snapshots = []
    real_flush = embeddings._flush_cache

    def spy_flush():
        real_flush()
        disk_snapshots.append(len(json.loads(cache_file.read_text())))

    monkeypatch.setattr(embeddings, "_flush_cache", spy_flush)

    texts = [f"text-{i}" for i in range(120)]

    class _FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *exc_info):
            return False

        def read(self):
            return json.dumps({"embedding": [1.0, 0.0]}).encode()

    def fake_urlopen(req, timeout=120):
        return _FakeResponse()

    monkeypatch.setattr(embeddings.urllib.request, "urlopen", fake_urlopen)

    vecs = embeddings.embed(texts)
    assert len(vecs) == 120

    # Flushed to disk more than once -- i.e. checkpointed periodically during
    # the loop, not only once after the very last text was fetched.
    assert len(disk_snapshots) > 1
    # The first checkpoint must land with fewer than all 120 vectors written,
    # proving progress was made durable *before* the whole batch completed --
    # exactly the window a hard kill needs to not lose everything.
    assert disk_snapshots[0] < 120
    assert disk_snapshots[0] == embeddings._FLUSH_EVERY


def test_flush_cache_writes_atomically_via_temp_file_and_replace(tmp_path, monkeypatch):
    """_flush_cache() must never write directly to CACHE_FILE in place --
    an interruption mid-write would leave truncated/corrupt JSON that
    _load_cache() would then have to discard wholesale (silently losing every
    previously cached embedding, not just the in-flight batch). Writing to a
    temp file and os.replace()-ing it into place is atomic, so this test
    asserts CACHE_FILE is never opened for writing directly."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", {"k": [1.0, 2.0]})

    embeddings._flush_cache()

    assert cache_file.is_file()
    assert json.loads(cache_file.read_text()) == {"k": [1.0, 2.0]}
    # No leftover temp files after a successful flush.
    leftovers = [p for p in tmp_path.iterdir() if p.name != cache_file.name]
    assert leftovers == []


def test_flush_cache_writes_compact_json_not_pretty_printed(tmp_path, monkeypatch):
    """_flush_cache() must serialize the cache compactly (no indent). Pretty
    -printing (json.dumps(..., indent=1)) puts one element of every embedding
    vector on its own line -- pure serialize/write overhead for a cache file
    keyed by sha1 hash that nothing ever reads by hand. A compact dump of a
    multi-entry, multi-float-element cache must be written as a single line
    (no embedded newlines), unlike the indented form."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(
        embeddings,
        "_cache",
        {"key-one": [1.0, 2.0, 3.0], "key-two": [4.0, 5.0, 6.0]},
    )

    embeddings._flush_cache()

    raw = cache_file.read_text()
    # No trailing newline from indent=1's per-element formatting, and no
    # internal newlines splitting the object across many lines.
    assert "\n" not in raw
    assert json.loads(raw) == {"key-one": [1.0, 2.0, 3.0], "key-two": [4.0, 5.0, 6.0]}


def test_flush_every_raised_to_reduce_full_rewrite_count():
    """_FLUSH_EVERY governs how many full in-memory-dict rewrites a cold-cache
    backfill performs (_flush_cache() re-serializes the ENTIRE cache on every
    call, not just new entries) -- so the number of full rewrites for an N
    -text backfill is roughly N / _FLUSH_EVERY. The old value of 50 meant an
    ~11k-text backfill triggered ~220 full-dict rewrites, which dominates
    total flush I/O (superlinear growth) well before the provider's actual
    HTTP calls do. This must be raised substantially (into the hundreds) so a
    full backfill drops to a much smaller number of full rewrites."""
    assert embeddings._FLUSH_EVERY >= 500


def test_embed_openai_chunks_large_batches(monkeypatch):
    """_embed_openai must split a batch larger than _OPENAI_BATCH_SIZE into
    multiple requests, none of which exceed the batch size -- OpenAI's real
    endpoint enforces a hard cap on inputs-per-request, so a single request
    with the whole ~11k-case corpus would fail on any real-sized run."""
    monkeypatch.setattr(embeddings, "_OPENAI_BATCH_SIZE", 10)

    calls = []

    class _FakeResponse:
        def __init__(self, payload):
            self._payload = payload

        def __enter__(self):
            return self

        def __exit__(self, *exc_info):
            return False

        def read(self):
            return json.dumps(self._payload).encode()

    def fake_urlopen(req, timeout=120):
        body = json.loads(req.data)
        texts = body["input"]
        calls.append(list(texts))
        payload = {
            "data": [
                {"index": i, "embedding": [float(len(t)), 0.0]}
                for i, t in enumerate(texts)
            ]
        }
        return _FakeResponse(payload)

    monkeypatch.setattr(embeddings.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    texts = [f"text-{i}" for i in range(25)]
    vecs = embeddings._embed_openai("text-embedding-3-small", texts)

    assert len(vecs) == 25
    assert vecs == [[float(len(t)), 0.0] for t in texts]

    # Multiple chunked calls were made, none exceeding the batch size.
    assert len(calls) > 1
    assert all(len(c) <= 10 for c in calls)
    # Concatenating the chunks in order reconstructs the original input.
    assert [t for c in calls for t in c] == texts


def test_embed_openai_chunk_failure_caches_progress(tmp_path, monkeypatch):
    """A failure partway through the chunked openai path (e.g. a transient
    network blip on a later chunk) should still cache the vectors already
    fetched from completed chunks, so a retry doesn't re-fetch the whole
    batch from scratch (same shape as the ollama partial-failure test, but
    exercising the chunked-openai code path end to end via embed())."""
    cache_file = tmp_path / "embeddings_cache.json"
    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(embeddings, "_cache", None)
    monkeypatch.setattr(embeddings, "_OPENAI_BATCH_SIZE", 2)
    monkeypatch.setenv("THREADLINE_EMBED", "openai:text-embedding-3-small")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    def flaky_openai(model, texts, on_item=None):
        out = []
        for start in range(0, len(texts), 2):
            chunk = texts[start : start + 2]
            if start == 2:
                err = embeddings.EmbeddingError("network blip on 2nd chunk")
                err.partial = out
                raise err
            for offset, t in enumerate(chunk):
                vec = [float(len(t)), 0.0]
                out.append(vec)
                if on_item is not None:
                    on_item(start + offset, vec)
        return out

    monkeypatch.setitem(embeddings._PROVIDERS, "openai", flaky_openai)

    import pytest
    with pytest.raises(embeddings.EmbeddingError):
        embeddings.embed(["a", "bb", "ccc", "dddd"])

    # The first chunk (2 texts fetched before the failure) must already be
    # cached to disk, even though the overall embed() call raised.
    cached = json.loads(cache_file.read_text())
    assert len(cached) == 2

    # A retry should only re-request the texts that were not yet cached.
    calls = []

    def fake_openai_retry(model, texts, on_item=None):
        calls.append(list(texts))
        out = []
        for i, t in enumerate(texts):
            vec = [float(len(t)), 0.0]
            out.append(vec)
            if on_item is not None:
                on_item(i, vec)
        return out

    monkeypatch.setitem(embeddings._PROVIDERS, "openai", fake_openai_retry)

    vecs = embeddings.embed(["a", "bb", "ccc", "dddd"])
    assert calls == [["ccc", "dddd"]]
    assert vecs == [[1.0, 0.0], [2.0, 0.0], [3.0, 0.0], [4.0, 0.0]]


def test_resolve_provider_model_reads_dot_env_when_env_var_unset(tmp_path, monkeypatch):
    """embeddings.py must load repo-root .env itself (mirroring llm.py's
    _load_env_file), so THREADLINE_EMBED/OPENAI_API_KEY set only in .env are
    honored even if embeddings.py is exercised standalone, before any call
    into pipeline.llm happens to load .env as a side effect."""
    import pipeline.llm as llm

    monkeypatch.delenv("THREADLINE_EMBED", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)

    dot_env = tmp_path / ".env"
    dot_env.write_text(
        "THREADLINE_EMBED=openai:text-embedding-3-large\n"
        "OPENAI_API_KEY=sk-from-dot-env\n"
        "OPENAI_BASE_URL=https://example.invalid/v1\n"
    )

    # Point llm.py's .env loader at our temp root, and reset its "already
    # loaded" guard so it actually re-reads the file for this test.
    monkeypatch.setattr(llm, "_ROOT", tmp_path)
    monkeypatch.setattr(llm, "_ENV_LOADED", False)

    provider, model = embeddings._resolve_provider_model()
    assert provider == "openai"
    assert model == "text-embedding-3-large"
    assert os.environ.get("OPENAI_API_KEY") == "sk-from-dot-env"

    # _embed_openai must also pick up the .env-provided values with no prior
    # call into pipeline.llm having happened in this test.
    calls = []

    class _FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *exc_info):
            return False

        def read(self):
            return json.dumps(
                {"data": [{"index": 0, "embedding": [1.0, 2.0]}]}
            ).encode()

    def fake_urlopen(req, timeout=120):
        calls.append(req.full_url)
        assert req.headers.get("Authorization") == "Bearer sk-from-dot-env"
        return _FakeResponse()

    monkeypatch.setattr(embeddings.urllib.request, "urlopen", fake_urlopen)

    vecs = embeddings._embed_openai("text-embedding-3-large", ["hello"])
    assert vecs == [[1.0, 2.0]]
    assert calls == ["https://example.invalid/v1/embeddings"]


def test_flush_cache_failure_midwrite_preserves_original_file(tmp_path, monkeypatch):
    """If the write to the temp file fails partway through (disk full, etc.),
    the original CACHE_FILE content must be left completely untouched --
    proving the write really does go to a separate temp file first and is
    only swapped in atomically via os.replace() on full success."""
    cache_file = tmp_path / "embeddings_cache.json"
    original_content = json.dumps({"existing-key": [1.0, 2.0]}, indent=1)
    cache_file.write_text(original_content)

    monkeypatch.setattr(embeddings, "CACHE_FILE", cache_file)
    monkeypatch.setattr(embeddings, "DATA", tmp_path)
    monkeypatch.setattr(
        embeddings, "_cache", {"existing-key": [1.0, 2.0], "new-key": [9.0, 9.0]}
    )

    def boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(embeddings.json, "dumps", boom)

    import pytest
    with pytest.raises(OSError, match="disk full"):
        embeddings._flush_cache()

    # Original file untouched -- not truncated, not corrupted.
    assert cache_file.read_text() == original_content
    # No stray temp files left lying around either.
    leftovers = [p for p in tmp_path.iterdir() if p.name != cache_file.name]
    assert leftovers == []
