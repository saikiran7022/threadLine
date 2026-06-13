"""Tests for pipeline/llm.py provider dispatch and cursor CLI integration."""
from __future__ import annotations

import subprocess
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

import pipeline.llm as llm


# --------------------------------------------------------------------------- #
# _cursor provider
# --------------------------------------------------------------------------- #

class TestCursorProvider:
    """Tests for the _cursor() provider function."""

    def _make_proc(self, returncode=0, stdout="hello", stderr=""):
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    def test_cursor_not_on_path_raises(self):
        with patch("shutil.which", return_value=None):
            with pytest.raises(RuntimeError, match="cursor.*not found on PATH"):
                llm._cursor("composer-2.5-fast", "hi", 100)

    def test_cursor_returns_stripped_stdout(self):
        proc = self._make_proc(stdout="  answer text  ")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                result = llm._cursor("composer-2.5-fast", "prompt", 100)
        assert result == "answer text"
        cmd = mock_run.call_args[0][0]
        assert cmd[0] == "cursor"
        assert "--print" in cmd
        assert "--model" in cmd
        assert "composer-2.5-fast" in cmd
        assert "--trust" in cmd
        assert "--output-format" in cmd
        assert "text" in cmd

    def test_cursor_uses_provided_model(self):
        proc = self._make_proc(stdout="ok")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                llm._cursor("claude-fable-5-high", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == "claude-fable-5-high"

    def test_cursor_falls_back_to_env_model(self, monkeypatch):
        monkeypatch.setenv("THREADLINE_CURSOR_MODEL", "gpt-5.3-codex")
        proc = self._make_proc(stdout="ok")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                llm._cursor("", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == "gpt-5.3-codex"

    def test_cursor_falls_back_to_default_model(self, monkeypatch):
        monkeypatch.delenv("THREADLINE_CURSOR_MODEL", raising=False)
        proc = self._make_proc(stdout="ok")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                llm._cursor("", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == llm._CURSOR_DEFAULT_MODEL

    def test_cursor_nonzero_exit_raises(self):
        proc = self._make_proc(returncode=1, stderr="auth failed")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc):
                with pytest.raises(RuntimeError, match="cursor agent failed"):
                    llm._cursor("composer-2.5-fast", "prompt", 100)

    def test_cursor_empty_output_raises(self):
        proc = self._make_proc(stdout="   ", stderr="")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc):
                with pytest.raises(RuntimeError, match="no output received"):
                    llm._cursor("composer-2.5-fast", "prompt", 100)

    def test_cursor_prompt_passed_as_positional_arg(self):
        proc = self._make_proc(stdout="answer")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                llm._cursor("composer-2.5-fast", "my prompt text", 100)
        cmd = mock_run.call_args[0][0]
        assert cmd[-1] == "my prompt text"


# --------------------------------------------------------------------------- #
# _default_chain cursor integration
# --------------------------------------------------------------------------- #

class TestDefaultChainCursor:
    """Tests for cursor step appended to the default chain."""

    def test_cursor_appended_when_on_path(self, monkeypatch):
        monkeypatch.delenv("THREADLINE_CURSOR_MODEL", raising=False)

        def fake_which(name):
            return "/usr/bin/cursor" if name == "cursor" else None

        with patch("shutil.which", side_effect=fake_which):
            chain = llm._default_chain("gate")

        assert chain[0] == "claude:claude-haiku-4-5"
        assert any(s.startswith("cursor:") for s in chain)
        cursor_step = next(s for s in chain if s.startswith("cursor:"))
        assert cursor_step == f"cursor:{llm._CURSOR_DEFAULT_MODEL}"

    def test_cursor_not_appended_when_absent(self):
        with patch("shutil.which", return_value=None):
            chain = llm._default_chain("gate")
        assert not any(s.startswith("cursor:") for s in chain)

    def test_cursor_appended_after_codex_when_both_present(self, monkeypatch):
        monkeypatch.delenv("THREADLINE_CURSOR_MODEL", raising=False)
        monkeypatch.delenv("THREADLINE_CODEX_MODEL", raising=False)

        def fake_which(name):
            return f"/usr/bin/{name}" if name in ("codex", "cursor") else None

        with patch("shutil.which", side_effect=fake_which):
            chain = llm._default_chain("extract")

        providers = [s.split(":")[0] for s in chain]
        assert providers.index("codex") < providers.index("cursor")

    def test_cursor_model_from_env(self, monkeypatch):
        monkeypatch.setenv("THREADLINE_CURSOR_MODEL", "claude-fable-5-high")

        def fake_which(name):
            return "/usr/bin/cursor" if name == "cursor" else None

        with patch("shutil.which", side_effect=fake_which):
            chain = llm._default_chain("judge")

        assert "cursor:claude-fable-5-high" in chain


# --------------------------------------------------------------------------- #
# _PROVIDERS registry
# --------------------------------------------------------------------------- #

def test_cursor_in_providers_registry():
    assert "cursor" in llm._PROVIDERS
    assert llm._PROVIDERS["cursor"] is llm._cursor


# --------------------------------------------------------------------------- #
# Quota / failover
# --------------------------------------------------------------------------- #

class TestCursorQuotaFailover:
    """Cursor quota/rate-limit errors should trip _is_quota() for fast failover."""

    @pytest.mark.parametrize("msg", [
        "cursor agent failed (1): 429 too many requests",
        "cursor agent failed (1): session limit reached",
        "cursor agent failed (1): usage limit exceeded",
        "cursor agent failed (1): rate limit hit",
    ])
    def test_quota_markers_detected(self, msg):
        assert llm._is_quota(msg)

    def test_cursor_quota_causes_immediate_failover(self):
        """ask_role() should not retry on quota; instead advance chain at once."""
        quota_proc = SimpleNamespace(returncode=1, stdout="", stderr="429 rate limit")
        ok_proc = SimpleNamespace(returncode=0, stdout="fallback answer", stderr="")

        call_count = {"n": 0}

        def fake_run(cmd, **kwargs):
            call_count["n"] += 1
            if "cursor" in cmd:
                return quota_proc
            return ok_proc

        # Build a chain: cursor (will quota) -> openai (will succeed)
        with patch.object(llm, "resolve_chain", return_value=["cursor:composer-2.5-fast", "openai:gpt-4o"]):
            with patch("shutil.which", return_value="/usr/bin/cursor"):
                with patch("subprocess.run", side_effect=fake_run):
                    # openai will fail too unless we also mock it; easier to
                    # test that cursor's quota triggers a RuntimeError from openai
                    # (since OPENAI_API_KEY isn't set in tests)
                    with pytest.raises(RuntimeError):
                        llm.ask_role("gate", "test prompt")

        # cursor should have been called exactly once (no retry on quota)
        assert call_count["n"] == 1
