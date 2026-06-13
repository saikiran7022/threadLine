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
