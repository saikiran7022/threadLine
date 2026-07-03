"""Tests for pipeline/llm.py provider dispatch and cursor CLI integration."""
from __future__ import annotations

import json
import subprocess
import sys
import types
from pathlib import Path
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

    def test_cursor_max_tokens_not_forwarded_to_cli(self):
        """Unlike _claude/_openai/_gemini/_ollama, `cursor agent --print` has
        no CLI flag to cap output length, so max_tokens is accepted only for
        interface parity with _PROVIDERS and must not appear anywhere in the
        argv as a stray/incorrect flag or value."""
        proc = self._make_proc(stdout="ok")
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                llm._cursor("composer-2.5-fast", "prompt", 123456)
        cmd = mock_run.call_args[0][0]
        assert "123456" not in cmd

    def test_cursor_docstring_documents_max_tokens_not_enforced(self):
        """Guard against silently rediscovering this as a mystery later: the
        docstring must explicitly say max_tokens is unenforced."""
        doc = llm._cursor.__doc__ or ""
        assert "max_tokens" in doc
        assert "NOT enforced" in doc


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

    @pytest.mark.parametrize("msg", [
        "connection reset after 42900ms of waiting",
        "request id trace-4293021 failed",
        "timeout after 4290000 ms",
        "port 42900 unreachable",
    ])
    def test_unrelated_numbers_containing_429_are_not_quota(self, msg):
        """A bare substring check for '429' false-positives on unrelated
        numbers (timeouts, trace ids, ports, byte counts) that merely contain
        the digits 429. Only an HTTP-status-like standalone '429' token
        should trip quota-fast-failover."""
        assert not llm._is_quota(msg)

    @pytest.mark.parametrize("msg", [
        "429 too many requests",
        "http 429",
        "error: status 429 received",
        "(429): rate limited",
    ])
    def test_standalone_429_token_is_still_quota(self, msg):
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
                    # openai will fail too unless we also mock it (OPENAI_API_KEY
                    # isn't set in tests); its non-quota error retries with real
                    # backoff, so patch time.sleep to keep this test hermetic and
                    # fast instead of burning ~30s of real wall-clock sleep.
                    with patch.object(llm.time, "sleep") as mock_sleep:
                        with pytest.raises(RuntimeError):
                            llm.ask_role("gate", "test prompt")

        # cursor should have been called exactly once (no retry on quota)
        assert call_count["n"] == 1
        # openai's non-quota error should have exhausted the default retries
        # (3 attempts -> 2 backoff sleeps of 10s, 20s) before the chain gave up.
        assert mock_sleep.call_args_list == [((10,),), ((20,),)]


# --------------------------------------------------------------------------- #
# _norm_chain
# --------------------------------------------------------------------------- #

class TestNormChain:
    """Tests for _norm_chain()'s list/comma-string handling and validation."""

    def test_accepts_list_of_steps(self):
        assert llm._norm_chain(["claude:m1", "openai:m2"]) == ["claude:m1", "openai:m2"]

    def test_accepts_comma_separated_string(self):
        assert llm._norm_chain("p1:m1,p2:m2") == ["p1:m1", "p2:m2"]

    def test_strips_whitespace_around_steps(self):
        assert llm._norm_chain(" p1:m1 , p2:m2 ") == ["p1:m1", "p2:m2"]

    def test_skips_empty_segments(self):
        assert llm._norm_chain("p1:m1,,p2:m2,") == ["p1:m1", "p2:m2"]

    def test_single_step_list_passthrough(self):
        assert llm._norm_chain(["ollama:llama3.1"]) == ["ollama:llama3.1"]

    def test_missing_colon_in_list_raises_system_exit(self):
        with pytest.raises(SystemExit, match="want 'provider:model'"):
            llm._norm_chain(["claude-haiku"])

    def test_missing_colon_in_comma_string_raises_system_exit(self):
        with pytest.raises(SystemExit, match="want 'provider:model'"):
            llm._norm_chain("claude-haiku")

    def test_all_comma_string_normalizes_to_empty_list(self):
        """_norm_chain() itself has no opinion on emptiness -- it just skips
        blank segments. The empty-chain guard lives in resolve_chain()."""
        assert llm._norm_chain(",") == []

    def test_all_whitespace_string_normalizes_to_empty_list(self):
        assert llm._norm_chain("   ") == []


# --------------------------------------------------------------------------- #
# _load_config
# --------------------------------------------------------------------------- #

class TestLoadConfig:
    """Tests for _load_config()'s file-read + caching + validation."""

    def test_no_file_returns_empty_dict(self, monkeypatch, tmp_path):
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        assert llm._load_config() == {}

    def test_invalid_json_raises_system_exit(self, monkeypatch, tmp_path):
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text("{not valid json")
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        with pytest.raises(SystemExit, match="llm_config.json is invalid"):
            llm._load_config()

    def test_json_array_raises_system_exit(self, monkeypatch, tmp_path):
        """A syntactically-valid JSON file that isn't an object (e.g. a bare
        list) must not be silently cached as-is — resolve_chain()'s `role in
        cfg` would then do list-membership checks instead of dict lookups,
        masking the misconfiguration instead of raising a clear error."""
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text(json.dumps(["claude:x"]))
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        with pytest.raises(SystemExit, match="llm_config.json is invalid"):
            llm._load_config()

    def test_json_scalar_raises_system_exit(self, monkeypatch, tmp_path):
        """A bare JSON scalar (e.g. `42`) must raise a clear SystemExit
        instead of an unhandled TypeError once resolve_chain() tries
        `role in cfg` against a non-iterable/non-dict value."""
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text("42")
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        with pytest.raises(SystemExit, match="llm_config.json is invalid"):
            llm._load_config()

    def test_json_string_raises_system_exit(self, monkeypatch, tmp_path):
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text(json.dumps("gate"))
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        with pytest.raises(SystemExit, match="llm_config.json is invalid"):
            llm._load_config()

    def test_json_array_via_resolve_chain_raises_system_exit_not_typeerror(
        self, monkeypatch, tmp_path
    ):
        """End-to-end repro of the reported bug: resolve_chain('gate') must
        raise SystemExit (not a bare TypeError) when llm_config.json holds a
        non-dict top-level value."""
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text("42")
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_GATE", raising=False)
        with pytest.raises(SystemExit, match="llm_config.json is invalid"):
            llm.resolve_chain("gate")

    def test_valid_json_is_loaded_and_then_cached(self, monkeypatch, tmp_path):
        pdir = tmp_path / "pipeline"
        pdir.mkdir()
        (pdir / "llm_config.json").write_text(json.dumps({"gate": ["ollama:llama3.1"]}))
        monkeypatch.setattr(llm, "_ROOT", tmp_path)
        monkeypatch.setattr(llm, "_config_cache", None)

        cfg = llm._load_config()
        assert cfg == {"gate": ["ollama:llama3.1"]}

        # Mutating the file afterwards must not change the cached result —
        # _load_config() only reads disk once per process.
        (pdir / "llm_config.json").write_text(json.dumps({"gate": ["changed:x"]}))
        assert llm._load_config() == {"gate": ["ollama:llama3.1"]}


# --------------------------------------------------------------------------- #
# resolve_chain — 3-level precedence: env var > llm_config.json > default
# --------------------------------------------------------------------------- #

class TestResolveChain:
    """Tests for resolve_chain()'s documented precedence order."""

    def test_env_var_wins_over_config_and_default(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("THREADLINE_GATE", "openai:gpt-4o-mini")
        monkeypatch.setattr(llm, "_config_cache", {"gate": ["ollama:llama3.1"]})
        with patch("shutil.which", return_value=None):
            chain = llm.resolve_chain("gate")
        assert chain == ["openai:gpt-4o-mini"]

    def test_config_wins_over_default_when_no_env_var(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_GATE", raising=False)
        monkeypatch.setattr(llm, "_config_cache", {"gate": ["ollama:llama3.1"]})
        with patch("shutil.which", return_value=None):
            chain = llm.resolve_chain("gate")
        assert chain == ["ollama:llama3.1"]

    def test_default_used_when_no_env_var_and_no_config_entry(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_GATE", raising=False)
        monkeypatch.setattr(llm, "_config_cache", {})
        with patch("shutil.which", return_value=None):
            chain = llm.resolve_chain("gate")
        assert chain == llm._BASE_CHAINS["gate"]

    def test_env_var_comma_separated_string_form(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("THREADLINE_EXTRACT", "claude:sonnet-x,openai:gpt-4o")
        monkeypatch.setattr(llm, "_config_cache", {})
        chain = llm.resolve_chain("extract")
        assert chain == ["claude:sonnet-x", "openai:gpt-4o"]

    def test_malformed_env_var_step_raises_system_exit(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("THREADLINE_GATE", "claude-haiku")  # missing ':'
        with pytest.raises(SystemExit, match="want 'provider:model'"):
            llm.resolve_chain("gate")

    def test_malformed_config_step_raises_system_exit(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_JUDGE", raising=False)
        monkeypatch.setattr(llm, "_config_cache", {"judge": ["claude-sonnet-no-provider"]})
        with pytest.raises(SystemExit, match="want 'provider:model'"):
            llm.resolve_chain("judge")

    def test_unknown_role_with_no_default_raises_system_exit(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_FOOBAR", raising=False)
        monkeypatch.setattr(llm, "_config_cache", {})
        with pytest.raises(SystemExit, match="no chain configured"):
            llm.resolve_chain("foobar")

    def test_all_comma_env_var_raises_system_exit_with_actionable_message(self, monkeypatch):
        """THREADLINE_GATE="," is a plausible copy-paste/typo that parses to
        all-blank segments -> []. Left unchecked, ask_role() would loop zero
        times and raise an opaque, empty-message RuntimeError; resolve_chain()
        must instead fail fast here with a message naming the env var."""
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("THREADLINE_GATE", ",")
        with pytest.raises(SystemExit, match="resolved to an empty list"):
            llm.resolve_chain("gate")

    def test_all_whitespace_env_var_raises_system_exit(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("THREADLINE_JUDGE", "   ")
        with pytest.raises(SystemExit, match="resolved to an empty list"):
            llm.resolve_chain("judge")

    def test_all_comma_config_value_raises_system_exit(self, monkeypatch):
        """The same guard must apply to the llm_config.json precedence level,
        not just the env-var one."""
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("THREADLINE_EXTRACT", raising=False)
        monkeypatch.setattr(llm, "_config_cache", {"extract": ","})
        with pytest.raises(SystemExit, match="resolved to an empty list"):
            llm.resolve_chain("extract")


# --------------------------------------------------------------------------- #
# _codex provider
# --------------------------------------------------------------------------- #

class TestCodexProvider:
    """Tests for the _codex() provider function: temp-file lifecycle, model
    precedence, and output fallback (file -> stdout -> error)."""

    def _make_proc(self, returncode=0, stdout="", stderr=""):
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    def test_codex_not_on_path_raises(self):
        with patch("shutil.which", return_value=None):
            with pytest.raises(RuntimeError, match="codex.*not found on PATH"):
                llm._codex("gpt-5.4", "hi", 100)

    def test_codex_not_on_path_never_creates_tempfile(self):
        with patch("shutil.which", return_value=None):
            with patch("tempfile.mkstemp") as mock_mkstemp:
                with pytest.raises(RuntimeError):
                    llm._codex("gpt-5.4", "hi", 100)
        mock_mkstemp.assert_not_called()

    def test_codex_reads_output_from_temp_file(self):
        def fake_run(cmd, **kwargs):
            idx = cmd.index("--output-last-message")
            Path(cmd[idx + 1]).write_text("  answer from file  ")
            return self._make_proc(stdout="")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                result = llm._codex("gpt-5.4", "prompt", 100)
        assert result == "answer from file"

    def test_codex_falls_back_to_stdout_when_file_empty(self):
        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="  stdout answer  ")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                result = llm._codex("gpt-5.4", "prompt", 100)
        assert result == "stdout answer"

    def test_codex_raises_when_file_and_stdout_both_empty(self):
        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                with pytest.raises(RuntimeError, match="no output received"):
                    llm._codex("gpt-5.4", "prompt", 100)

    def test_codex_nonzero_exit_raises(self):
        def fake_run(cmd, **kwargs):
            return self._make_proc(returncode=1, stderr="boom")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                with pytest.raises(RuntimeError, match="codex exec failed"):
                    llm._codex("gpt-5.4", "prompt", 100)

    def test_codex_temp_file_unlinked_on_nonzero_exit(self):
        captured = {}

        def fake_run(cmd, **kwargs):
            idx = cmd.index("--output-last-message")
            captured["path"] = cmd[idx + 1]
            return self._make_proc(returncode=1, stderr="boom")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                with pytest.raises(RuntimeError):
                    llm._codex("gpt-5.4", "prompt", 100)
        assert not Path(captured["path"]).exists()

    def test_codex_temp_file_unlinked_when_subprocess_raises(self):
        captured = {}

        def fake_run(cmd, **kwargs):
            idx = cmd.index("--output-last-message")
            captured["path"] = cmd[idx + 1]
            raise subprocess.TimeoutExpired("codex", 300)

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run):
                with pytest.raises(subprocess.TimeoutExpired):
                    llm._codex("gpt-5.4", "prompt", 100)
        assert not Path(captured["path"]).exists()

    def test_codex_uses_model_arg_directly(self):
        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("my-model", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == "my-model"
        env = mock_run.call_args[1]["env"]
        assert env["OPENAI_MODEL"] == "my-model"

    def test_codex_falls_back_to_env_model_when_model_arg_empty(self, monkeypatch):
        monkeypatch.setenv("THREADLINE_CODEX_MODEL", "gpt-9000")

        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == "gpt-9000"

    def test_codex_falls_back_to_default_model_when_no_arg_no_env(self, monkeypatch):
        monkeypatch.delenv("THREADLINE_CODEX_MODEL", raising=False)

        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == llm._CODEX_DEFAULT_MODEL

    def test_codex_ignores_per_role_env_var(self, monkeypatch):
        """_codex() itself only resolves THREADLINE_CODEX_MODEL (the global
        override); the per-role THREADLINE_CODEX_<ROLE>_MODEL is resolved by
        _codex_model_for_role() *before* ask_role() ever calls the provider,
        so a per-role var left set in the environment must have no effect
        here."""
        monkeypatch.delenv("THREADLINE_CODEX_MODEL", raising=False)
        monkeypatch.setenv("THREADLINE_CODEX_GATE_MODEL", "should-not-be-used")

        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("", "prompt", 100)
        cmd = mock_run.call_args[0][0]
        idx = cmd.index("--model")
        assert cmd[idx + 1] == llm._CODEX_DEFAULT_MODEL

    def test_codex_in_providers_registry(self):
        assert "codex" in llm._PROVIDERS
        assert llm._PROVIDERS["codex"] is llm._codex

    def test_codex_exec_argv_uses_safe_non_contradictory_sandbox_flags(self):
        """Regression test for a drift where `-s read-only` (sandbox mode)
        was combined with `--dangerously-bypass-approvals-and-sandbox` in the
        same invocation — a contradictory pairing that either silently runs
        the session fully unsandboxed/unapproved or gets rejected by the CLI.
        The exec argv must contain the safe, mutually-consistent
        `--sandbox read-only --ask-for-approval never` pair and must NOT
        contain the bypass flag (nor the short `-s` alias)."""

        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("gpt-5.4", "prompt", 100)
        cmd = mock_run.call_args[0][0]

        assert "--dangerously-bypass-approvals-and-sandbox" not in cmd
        assert "-s" not in cmd
        assert "--sandbox" in cmd
        assert cmd[cmd.index("--sandbox") + 1] == "read-only"
        assert "--ask-for-approval" in cmd
        assert cmd[cmd.index("--ask-for-approval") + 1] == "never"
        assert "--ephemeral" in cmd

    def test_codex_max_tokens_not_forwarded_to_cli(self):
        """Unlike _claude/_openai/_gemini/_ollama, `codex exec` has no CLI flag
        to cap output length, so max_tokens is accepted only for interface
        parity with _PROVIDERS and must not appear anywhere in the argv or
        env (as a stray/incorrect flag or value)."""
        def fake_run(cmd, **kwargs):
            return self._make_proc(stdout="ok")

        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=fake_run) as mock_run:
                llm._codex("gpt-5.4", "prompt", 123456)
        cmd = mock_run.call_args[0][0]
        env = mock_run.call_args[1]["env"]
        assert "123456" not in cmd
        assert "123456" not in env.values()

    def test_codex_docstring_documents_max_tokens_not_enforced(self):
        """Guard against silently rediscovering this as a mystery later: the
        docstring must explicitly say max_tokens is unenforced."""
        doc = llm._codex.__doc__ or ""
        assert "max_tokens" in doc
        assert "NOT enforced" in doc


# --------------------------------------------------------------------------- #
# _claude provider
# --------------------------------------------------------------------------- #

class TestClaudeProvider:
    """Direct coverage for _claude() — the default first step of every
    baked-in chain (gate/extract/judge), covering both the SDK path
    (ANTHROPIC_API_KEY set) and the `claude -p` CLI fallback path."""

    def _fake_sdk_module(self, mock_client):
        """Build a fake `anthropic` module exposing Anthropic() -> mock_client,
        installed into sys.modules so `import anthropic` inside _claude()
        resolves to it without needing the real package installed."""
        return patch.dict(
            sys.modules,
            {"anthropic": SimpleNamespace(Anthropic=MagicMock(return_value=mock_client))},
        )

    def _make_block(self, text=None, type_="text"):
        return SimpleNamespace(type=type_, text=text)

    # -- SDK path -------------------------------------------------------- #

    def test_sdk_path_used_when_api_key_set(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setattr(llm, "_sdk_client", None)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")

        mock_client = MagicMock()
        mock_client.messages.create.return_value = SimpleNamespace(
            content=[self._make_block(text="  hello from claude  ")]
        )

        with self._fake_sdk_module(mock_client):
            result = llm._claude("claude-sonnet-4-6", "prompt text", 321)

        assert result == "hello from claude"
        _, kwargs = mock_client.messages.create.call_args
        assert kwargs["model"] == "claude-sonnet-4-6"
        assert kwargs["max_tokens"] == 321
        assert kwargs["messages"] == [{"role": "user", "content": "prompt text"}]

    def test_sdk_path_skips_non_text_blocks(self, monkeypatch):
        """Content blocks without type == 'text' (e.g. tool_use) must be
        filtered out of the joined result, not concatenated in."""
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setattr(llm, "_sdk_client", None)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")

        mock_client = MagicMock()
        mock_client.messages.create.return_value = SimpleNamespace(
            content=[
                self._make_block(text="ignored tool payload", type_="tool_use"),
                self._make_block(text="real answer"),
            ]
        )

        with self._fake_sdk_module(mock_client):
            result = llm._claude("claude-sonnet-4-6", "prompt", 100)

        assert result == "real answer"

    def test_sdk_client_constructed_once_and_reused(self, monkeypatch):
        """The module-level _sdk_client singleton must only be built on the
        first call; subsequent calls reuse it instead of re-constructing."""
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setattr(llm, "_sdk_client", None)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")

        mock_client = MagicMock()
        mock_client.messages.create.return_value = SimpleNamespace(
            content=[self._make_block(text="ok")]
        )
        mock_anthropic_cls = MagicMock(return_value=mock_client)

        with patch.dict(sys.modules, {"anthropic": SimpleNamespace(Anthropic=mock_anthropic_cls)}):
            llm._claude("claude-sonnet-4-6", "prompt one", 100)
            llm._claude("claude-sonnet-4-6", "prompt two", 100)

        mock_anthropic_cls.assert_called_once()
        assert mock_client.messages.create.call_count == 2

    # -- CLI path ---------------------------------------------------------- #

    def test_cli_path_used_when_no_api_key(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        proc = SimpleNamespace(returncode=0, stdout="  cli answer  ", stderr="")
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=proc) as mock_run:
                result = llm._claude("claude-sonnet-4-6", "prompt text", 100)

        assert result == "cli answer"
        args, kwargs = mock_run.call_args
        assert args[0] == ["claude", "-p", "--model", "claude-sonnet-4-6"]
        assert kwargs["input"] == "prompt text"

    def test_cli_path_raises_when_no_api_key_and_no_binary(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        with patch("shutil.which", return_value=None):
            with pytest.raises(RuntimeError, match="no ANTHROPIC_API_KEY and no `claude` CLI"):
                llm._claude("claude-sonnet-4-6", "hi", 100)

    def test_cli_path_nonzero_exit_raises_with_truncated_stderr(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        proc = SimpleNamespace(returncode=1, stdout="", stderr="boom " * 100)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=proc):
                with pytest.raises(RuntimeError, match="claude CLI failed") as exc_info:
                    llm._claude("claude-sonnet-4-6", "hi", 100)

        # Error text is truncated to the first 300 chars of stderr/stdout.
        msg = str(exc_info.value)
        err_part = msg.split("claude CLI failed: ", 1)[1]
        assert len(err_part) <= 300

    def test_cli_path_falls_back_to_stdout_when_stderr_empty_on_failure(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        proc = SimpleNamespace(returncode=1, stdout="stdout error text", stderr="")
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=proc):
                with pytest.raises(RuntimeError, match="stdout error text"):
                    llm._claude("claude-sonnet-4-6", "hi", 100)

    def test_claude_in_providers_registry(self):
        assert "claude" in llm._PROVIDERS
        assert llm._PROVIDERS["claude"] is llm._claude


# --------------------------------------------------------------------------- #
# ask() legacy wrapper + backend() diagnostics
# --------------------------------------------------------------------------- #

class TestAskLegacyWrapper:
    """ask() is kept for backward compatibility and should delegate straight
    to _claude() with no failover of its own."""

    def test_ask_delegates_to_claude_provider(self, monkeypatch):
        captured = {}

        def fake_claude(model, prompt, max_tokens):
            captured["args"] = (model, prompt, max_tokens)
            return "delegated result"

        with patch.object(llm, "_claude", fake_claude):
            result = llm.ask("claude-sonnet-4-6", "hello", 250)

        assert result == "delegated result"
        assert captured["args"] == ("claude-sonnet-4-6", "hello", 250)

    def test_ask_default_max_tokens(self, monkeypatch):
        captured = {}

        def fake_claude(model, prompt, max_tokens):
            captured["max_tokens"] = max_tokens
            return "ok"

        with patch.object(llm, "_claude", fake_claude):
            llm.ask("claude-sonnet-4-6", "hello")

        assert captured["max_tokens"] == 500


class TestBackendDiagnostic:
    """backend() reports which Claude access path is active — used for
    pre-flight logging/diagnostics, not for dispatch itself."""

    def test_backend_reports_sdk_when_api_key_set(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key")
        assert llm.backend() == "sdk"

    def test_backend_reports_cli_when_no_key_but_binary_on_path(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            assert llm.backend() == "cli"

    def test_backend_reports_none_when_neither_available(self, monkeypatch):
        monkeypatch.setattr(llm, "_ENV_LOADED", True)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value=None):
            assert llm.backend() == "none"


# --------------------------------------------------------------------------- #
# _openai provider
# --------------------------------------------------------------------------- #

class TestOpenAIProvider:
    """Direct coverage for _openai() — previously only reachable indirectly
    via chain/failover tests with fake provider functions."""

    def test_openai_no_api_key_raises(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with pytest.raises(RuntimeError, match="OPENAI_API_KEY not set"):
            llm._openai("gpt-4o", "hi", 100)

    def test_openai_forwards_max_tokens_and_returns_stripped_text(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "fake-key")
        mock_message = SimpleNamespace(content="  hello from openai  ")
        mock_choice = SimpleNamespace(message=mock_message)
        mock_response = SimpleNamespace(choices=[mock_choice])
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai_cls = MagicMock(return_value=mock_client)

        with patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=mock_openai_cls)}):
            result = llm._openai("gpt-4o", "prompt text", 321)

        assert result == "hello from openai"
        _, kwargs = mock_client.chat.completions.create.call_args
        assert kwargs["model"] == "gpt-4o"
        assert kwargs["max_tokens"] == 321
        assert kwargs["messages"] == [{"role": "user", "content": "prompt text"}]

    def test_openai_empty_content_returns_empty_string(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "fake-key")
        mock_message = SimpleNamespace(content=None)
        mock_choice = SimpleNamespace(message=mock_message)
        mock_response = SimpleNamespace(choices=[mock_choice])
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai_cls = MagicMock(return_value=mock_client)

        with patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=mock_openai_cls)}):
            result = llm._openai("gpt-4o", "prompt", 100)
        assert result == ""


# --------------------------------------------------------------------------- #
# _gemini provider
# --------------------------------------------------------------------------- #

class TestGeminiProvider:
    """Direct coverage for _gemini(), including the max_tokens-forwarding
    regression: previously the provider dropped max_tokens entirely and
    called generate_content() with no output-length config at all, unlike
    every other provider in the failover chain."""

    def test_gemini_no_api_key_raises(self, monkeypatch):
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        with pytest.raises(RuntimeError, match="GOOGLE_API_KEY not set"):
            llm._gemini("gemini-2.0-flash", "hi", 100)

    def _patch_genai(self, mock_client, config_cls):
        fake_types = SimpleNamespace(GenerateContentConfig=config_cls)
        fake_genai = SimpleNamespace(Client=MagicMock(return_value=mock_client), types=fake_types)
        fake_google = types.ModuleType("google")
        fake_google.genai = fake_genai
        return patch.dict(sys.modules, {
            "google": fake_google,
            "google.genai": fake_genai,
            "google.genai.types": fake_types,
        })

    def test_gemini_forwards_max_tokens(self, monkeypatch):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        mock_response = SimpleNamespace(text="  hello from gemini  ")
        mock_client = MagicMock()
        mock_client.models.generate_content.return_value = mock_response

        captured_config_kwargs = {}

        def fake_config(**kwargs):
            captured_config_kwargs.update(kwargs)
            return SimpleNamespace(**kwargs)

        with self._patch_genai(mock_client, fake_config):
            result = llm._gemini("gemini-2.0-flash", "prompt text", 321)

        assert result == "hello from gemini"
        assert captured_config_kwargs.get("max_output_tokens") == 321
        _, kwargs = mock_client.models.generate_content.call_args
        assert kwargs["model"] == "gemini-2.0-flash"
        assert kwargs["contents"] == "prompt text"
        assert "config" in kwargs

    def test_gemini_empty_text_returns_empty_string(self, monkeypatch):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        mock_response = SimpleNamespace(text=None)
        mock_client = MagicMock()
        mock_client.models.generate_content.return_value = mock_response

        with self._patch_genai(mock_client, lambda **kw: SimpleNamespace(**kw)):
            result = llm._gemini("gemini-2.0-flash", "prompt", 100)
        assert result == ""


# --------------------------------------------------------------------------- #
# _ollama provider
# --------------------------------------------------------------------------- #

class TestOllamaProvider:
    """Direct coverage for _ollama() (the chat provider in llm.py, not
    embeddings.py) — request body/host resolution and response parsing."""

    def test_ollama_sends_num_predict_and_default_host(self, monkeypatch):
        monkeypatch.delenv("OLLAMA_HOST", raising=False)
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({"response": "  hello from ollama  "}).encode()

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            captured["body"] = json.loads(req.data.decode())
            return FakeResp()

        with patch.object(llm.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = llm._ollama("llama3.1", "prompt text", 250)

        assert result == "hello from ollama"
        assert captured["url"] == "http://localhost:11434/api/generate"
        assert captured["body"]["model"] == "llama3.1"
        assert captured["body"]["prompt"] == "prompt text"
        assert captured["body"]["options"]["num_predict"] == 250

    def test_ollama_uses_custom_host(self, monkeypatch):
        monkeypatch.setenv("OLLAMA_HOST", "http://example.internal:9999")
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({"response": "ok"}).encode()

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            return FakeResp()

        with patch.object(llm.urllib.request, "urlopen", side_effect=fake_urlopen):
            llm._ollama("llama3.1", "prompt", 100)
        assert captured["url"] == "http://example.internal:9999/api/generate"

    def test_ollama_missing_response_key_returns_empty_string(self, monkeypatch):
        monkeypatch.delenv("OLLAMA_HOST", raising=False)

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({}).encode()

        def fake_urlopen(req, timeout=None):
            return FakeResp()

        with patch.object(llm.urllib.request, "urlopen", side_effect=fake_urlopen):
            result = llm._ollama("llama3.1", "prompt", 100)
        assert result == ""


# --------------------------------------------------------------------------- #
# ask_role — retry/backoff/multi-step-failover
# --------------------------------------------------------------------------- #

class TestAskRole:
    """Direct coverage of ask_role()'s retry/backoff/failover core, with
    time.sleep patched to a no-op so tests don't actually wait 10-20s."""

    def _patch_sleep(self):
        return patch.object(llm.time, "sleep")

    def test_transient_error_then_success_within_same_step_uses_backoff(self):
        """A non-quota error on attempt 1 that succeeds on attempt 2 should
        retry (sleeping 10s once) rather than failing over, and the eventual
        success value must be returned."""
        calls = {"n": 0}

        def flaky(model, prompt, max_tokens):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("transient network blip")
            return "success on retry"

        with patch.object(llm, "resolve_chain", return_value=["claude:m1"]):
            with patch.object(llm, "_PROVIDERS", {"claude": flaky}):
                with self._patch_sleep() as mock_sleep:
                    result = llm.ask_role("gate", "prompt")

        assert result == "success on retry"
        assert calls["n"] == 2
        mock_sleep.assert_called_once_with(10)

    def test_persistent_non_quota_error_advances_to_next_step(self):
        """A non-quota error that persists through all `retries` attempts on
        step 1 must exhaust that step's retries (with 10s, 20s backoff) and
        then advance to the next chain step, not just quota errors."""
        calls = {"claude": 0, "openai": 0}

        def always_fails(model, prompt, max_tokens):
            calls["claude"] += 1
            raise RuntimeError("persistent transient failure")

        def succeeds(model, prompt, max_tokens):
            calls["openai"] += 1
            return "fallback success"

        with patch.object(llm, "resolve_chain", return_value=["claude:m1", "openai:m2"]):
            with patch.object(llm, "_PROVIDERS", {"claude": always_fails, "openai": succeeds}):
                with self._patch_sleep() as mock_sleep:
                    result = llm.ask_role("gate", "prompt", retries=3)

        assert result == "fallback success"
        assert calls["claude"] == 3  # all 3 attempts used before advancing
        assert calls["openai"] == 1
        assert mock_sleep.call_args_list == [((10,),), ((20,),)]

    def test_all_steps_failing_raises_runtime_error_with_all_summaries(self):
        """When every chain step fails, the final RuntimeError must contain
        every per-step failure summary joined via ' | '."""
        def fails_a(model, prompt, max_tokens):
            raise RuntimeError("step A failure")

        def fails_b(model, prompt, max_tokens):
            raise RuntimeError("step B failure")

        with patch.object(llm, "resolve_chain", return_value=["claude:m1", "openai:m2"]):
            with patch.object(llm, "_PROVIDERS", {"claude": fails_a, "openai": fails_b}):
                with self._patch_sleep():
                    with pytest.raises(RuntimeError) as exc_info:
                        llm.ask_role("gate", "prompt", retries=1)

        msg = str(exc_info.value)
        assert "claude:m1" in msg
        assert "step A failure" in msg
        assert "openai:m2" in msg
        assert "step B failure" in msg
        assert " | " in msg

    def test_unknown_provider_in_chain_is_skipped_not_raised(self):
        """A chain step naming an unregistered provider should be recorded as
        an error and skipped (fn is None branch), not raise immediately —
        the next valid step must still get a chance to run."""
        def succeeds(model, prompt, max_tokens):
            return "ok from valid step"

        with patch.object(llm, "resolve_chain", return_value=["bogus:m1", "claude:m2"]):
            with patch.object(llm, "_PROVIDERS", {"claude": succeeds}):
                with self._patch_sleep() as mock_sleep:
                    result = llm.ask_role("gate", "prompt")

        assert result == "ok from valid step"
        # The unknown step never attempted, so no retry sleep for it.
        mock_sleep.assert_not_called()

    def test_unknown_provider_only_in_chain_raises_with_unknown_provider_message(self):
        with patch.object(llm, "resolve_chain", return_value=["bogus:m1"]):
            with patch.object(llm, "_PROVIDERS", {}):
                with pytest.raises(RuntimeError, match="unknown provider"):
                    llm.ask_role("gate", "prompt")
