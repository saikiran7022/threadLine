"""Tests for pipeline/embeddings.py — pure-python cosine, cache hit/miss.

No network: provider functions are monkeypatched.
"""
from __future__ import annotations

import json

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
