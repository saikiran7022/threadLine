"""Tests for pipeline/verify_llm_clis.py — all subprocesses are mocked."""
from __future__ import annotations

import subprocess
from types import SimpleNamespace
from unittest.mock import patch

import pytest

import pipeline.verify_llm_clis as vcli


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _proc(returncode=0, stdout="", stderr=""):
    return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)


# --------------------------------------------------------------------------- #
# _providers_in_use
# --------------------------------------------------------------------------- #

class TestProvidersInUse:
    def test_extracts_providers_from_all_three_roles(self):
        chains = {
            "gate": ["claude:claude-haiku-4-5"],
            "extract": ["codex:gpt-4o"],
            "judge": ["cursor:composer-2.5"],
        }
        with patch("pipeline.verify_llm_clis.resolve_chain", side_effect=lambda r: chains[r]):
            result = vcli._providers_in_use()
        assert result == {"claude", "codex", "cursor"}

    def test_deduplicates_providers_across_roles(self):
        chains = {
            "gate": ["claude:claude-haiku-4-5"],
            "extract": ["claude:claude-sonnet-4-6"],
            "judge": ["claude:claude-sonnet-4-6"],
        }
        with patch("pipeline.verify_llm_clis.resolve_chain", side_effect=lambda r: chains[r]):
            result = vcli._providers_in_use()
        assert result == {"claude"}

    def test_mixed_sdk_and_cli_providers(self):
        chains = {
            "gate": ["openai:gpt-4o-mini"],
            "extract": ["openai:gpt-4o"],
            "judge": ["cursor:composer-2.5"],
        }
        with patch("pipeline.verify_llm_clis.resolve_chain", side_effect=lambda r: chains[r]):
            result = vcli._providers_in_use()
        assert result == {"openai", "cursor"}

    def test_handles_multi_step_chains(self):
        chains = {
            "gate": ["claude:claude-haiku-4-5", "codex:gpt-4o"],
            "extract": ["claude:claude-sonnet-4-6", "cursor:composer-2.5"],
            "judge": ["openai:gpt-4o"],
        }
        with patch("pipeline.verify_llm_clis.resolve_chain", side_effect=lambda r: chains[r]):
            result = vcli._providers_in_use()
        assert result == {"claude", "codex", "cursor", "openai"}


# --------------------------------------------------------------------------- #
# _check_claude
# --------------------------------------------------------------------------- #

class TestCheckClaude:
    def test_sdk_key_present_passes_without_subprocess(self, monkeypatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
        # No shutil.which or subprocess calls should be made
        with patch("shutil.which") as mock_which:
            vcli._check_claude()
        mock_which.assert_not_called()

    def test_no_key_no_binary_raises_with_actionable_message(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value=None):
            with pytest.raises(SystemExit, match="no ANTHROPIC_API_KEY"):
                vcli._check_claude()

    def test_no_key_no_binary_message_mentions_both_options(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value=None):
            with pytest.raises(SystemExit) as exc_info:
                vcli._check_claude()
        msg = str(exc_info.value)
        assert "Option A" in msg and "Option B" in msg

    def test_cli_version_ok_passes(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=_proc(stdout="claude 1.2.3")):
                vcli._check_claude()  # no raise

    def test_cli_version_nonzero_raises(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=_proc(returncode=1, stderr="broken")):
                with pytest.raises(SystemExit, match="exited 1"):
                    vcli._check_claude()

    def test_cli_version_timeout_raises(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("claude", 10)):
                with pytest.raises(SystemExit, match="timed out"):
                    vcli._check_claude()

    def test_cli_version_uses_correct_args(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", return_value=_proc(stdout="v1")) as mock_run:
                vcli._check_claude()
        cmd = mock_run.call_args[0][0]
        assert cmd == ["claude", "--version"]

    def test_binary_vanishes_before_exec_raises_system_exit_not_raw_error(self, monkeypatch):
        """TOCTOU window: shutil.which() finds the binary, but it is removed/
        unlinked before subprocess.run() actually execs it (real risk in
        ephemeral/containerized environments with transient PATH entries).
        This must surface as the module's actionable SystemExit, not an
        uncaught FileNotFoundError."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", side_effect=FileNotFoundError("binary vanished")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_claude()

    def test_binary_not_executable_raises_system_exit_not_raw_error(self, monkeypatch):
        """A broken symlink or wrong-mode file found on PATH raises
        PermissionError from subprocess.run(); this must also surface as
        SystemExit rather than propagating raw."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/claude"):
            with patch("subprocess.run", side_effect=PermissionError("not executable")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_claude()


# --------------------------------------------------------------------------- #
# _check_codex
# --------------------------------------------------------------------------- #

class TestCheckCodex:
    def test_no_binary_raises(self):
        with patch("shutil.which", return_value=None):
            with pytest.raises(SystemExit, match="'codex' binary not found"):
                vcli._check_codex()

    def test_no_api_key_subscription_auth_passes(self, monkeypatch):
        """Binary present + no OPENAI_API_KEY → subscription auth assumed, should pass."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(stdout="codex 0.1.0")):
                vcli._check_codex()  # no raise — ChatGPT Plus subscription auth OK

    def test_binary_and_key_and_version_ok_passes(self, monkeypatch):
        """Binary present + OPENAI_API_KEY set → API key auth, should pass."""
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(stdout="codex 0.1.0")):
                vcli._check_codex()  # no raise

    def test_version_nonzero_raises(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(returncode=2, stderr="oops")):
                with pytest.raises(SystemExit, match="exited 2"):
                    vcli._check_codex()

    def test_version_nonzero_raises_without_api_key(self, monkeypatch):
        """Even with subscription auth (no key), a broken binary still fails."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(returncode=1, stderr="bad binary")):
                with pytest.raises(SystemExit, match="exited 1"):
                    vcli._check_codex()

    def test_version_timeout_raises(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("codex", 10)):
                with pytest.raises(SystemExit, match="timed out"):
                    vcli._check_codex()

    def test_version_timeout_raises_without_api_key(self, monkeypatch):
        """Timeout is still an error regardless of auth method."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("codex", 10)):
                with pytest.raises(SystemExit, match="timed out"):
                    vcli._check_codex()

    def test_version_uses_correct_args(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(stdout="v0.1")) as mock_run:
                vcli._check_codex()
        cmd = mock_run.call_args[0][0]
        assert cmd == ["codex", "--version"]

    def test_version_uses_correct_args_without_api_key(self, monkeypatch):
        """codex --version is always called regardless of whether API key is set."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", return_value=_proc(stdout="v0.1")) as mock_run:
                vcli._check_codex()
        cmd = mock_run.call_args[0][0]
        assert cmd == ["codex", "--version"]

    def test_binary_vanishes_before_exec_raises_system_exit_not_raw_error(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=FileNotFoundError("binary vanished")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_codex()

    def test_binary_not_executable_raises_system_exit_not_raw_error(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("shutil.which", return_value="/usr/bin/codex"):
            with patch("subprocess.run", side_effect=PermissionError("not executable")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_codex()


# --------------------------------------------------------------------------- #
# _check_cursor
# --------------------------------------------------------------------------- #

class TestCheckCursor:
    def test_no_binary_raises(self):
        with patch("shutil.which", return_value=None):
            with pytest.raises(SystemExit, match="'cursor' binary not found"):
                vcli._check_cursor()

    def test_agent_status_ok_passes(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=_proc(stdout="authenticated")):
                vcli._check_cursor()  # no raise

    def test_agent_status_nonzero_raises(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=_proc(returncode=1, stderr="not logged in")):
                with pytest.raises(SystemExit, match="not authenticated"):
                    vcli._check_cursor()

    def test_agent_status_timeout_raises(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("cursor", 15)):
                with pytest.raises(SystemExit, match="timed out"):
                    vcli._check_cursor()

    def test_agent_status_uses_correct_args(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=_proc()) as mock_run:
                vcli._check_cursor()
        cmd = mock_run.call_args[0][0]
        assert cmd == ["cursor", "agent", "status"]

    def test_failure_message_mentions_login_fix(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", return_value=_proc(returncode=1, stderr="unauthenticated")):
                with pytest.raises(SystemExit) as exc_info:
                    vcli._check_cursor()
        assert "cursor agent login" in str(exc_info.value)

    def test_binary_vanishes_before_exec_raises_system_exit_not_raw_error(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", side_effect=FileNotFoundError("binary vanished")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_cursor()

    def test_binary_not_executable_raises_system_exit_not_raw_error(self):
        with patch("shutil.which", return_value="/usr/bin/cursor"):
            with patch("subprocess.run", side_effect=PermissionError("not executable")):
                with pytest.raises(SystemExit, match="could not be executed"):
                    vcli._check_cursor()


# --------------------------------------------------------------------------- #
# verify_llm_clis — integration
# --------------------------------------------------------------------------- #

class TestVerifyLlmClis:
    def test_skips_non_cli_providers(self, capsys):
        """openai/gemini/ollama have no _CLI_CHECKS entry — nothing to verify."""
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"openai", "gemini"}):
            vcli.verify_llm_clis()
        out = capsys.readouterr().out
        assert "skipping" in out.lower()

    def test_runs_check_for_claude_in_chain(self, monkeypatch, capsys):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"claude"}):
            vcli.verify_llm_clis()
        out = capsys.readouterr().out
        assert "claude" in out
        assert "ok" in out

    def test_reports_count_of_checked_providers(self, monkeypatch, capsys):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"claude", "codex"}):
            with patch("shutil.which", return_value="/usr/bin/codex"):
                with patch("subprocess.run", return_value=_proc(stdout="v1")):
                    vcli.verify_llm_clis()
        out = capsys.readouterr().out
        assert "2 CLI provider(s) verified" in out

    def test_codex_passes_without_api_key_subscription_auth(self, monkeypatch, capsys):
        """Codex should be verified OK with subscription auth (no OPENAI_API_KEY)."""
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"codex"}):
            with patch("shutil.which", return_value="/usr/bin/codex"):
                with patch("subprocess.run", return_value=_proc(stdout="codex 0.1.0")):
                    vcli.verify_llm_clis()
        out = capsys.readouterr().out
        assert "codex" in out
        assert "ok" in out

    def test_exits_on_first_failure(self, monkeypatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"claude"}):
            with patch("shutil.which", return_value=None):
                with pytest.raises(SystemExit):
                    vcli.verify_llm_clis()

    def test_cursor_failure_exits_with_actionable_message(self):
        with patch("pipeline.verify_llm_clis._providers_in_use", return_value={"cursor"}):
            with patch("shutil.which", return_value="/usr/bin/cursor"):
                with patch("subprocess.run", return_value=_proc(returncode=1, stderr="no session")):
                    with pytest.raises(SystemExit) as exc_info:
                        vcli.verify_llm_clis()
        assert "cursor agent login" in str(exc_info.value)

    def test_all_three_clis_pass(self, monkeypatch, capsys):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        with patch("pipeline.verify_llm_clis._providers_in_use",
                   return_value={"claude", "codex", "cursor"}):
            with patch("shutil.which", return_value="/usr/bin/x"):
                with patch("subprocess.run", return_value=_proc(stdout="version ok")):
                    vcli.verify_llm_clis()
        out = capsys.readouterr().out
        assert "3 CLI provider(s) verified" in out


# --------------------------------------------------------------------------- #
# run.py integration — flag and env var wiring
# --------------------------------------------------------------------------- #

class TestRunPyIntegration:
    """Verify that run.py triggers verify_llm_clis correctly."""

    def _run_main(self, args: list[str]) -> None:
        """Import-isolated call to pipeline.run.main()."""
        import sys
        from unittest.mock import patch as _patch
        saved = sys.argv[:]
        sys.argv = ["pipeline.run"] + args
        try:
            # Patch away the actual pipeline stages so we only test the verify path
            with _patch("pipeline.run.ingest"), \
                 _patch("pipeline.run.extract"), \
                 _patch("pipeline.run.correlate"), \
                 _patch("pipeline.run.build_site"), \
                 _patch("pipeline.run.ingest_cases"):
                import pipeline.run as run_mod
                run_mod.main()
        finally:
            sys.argv = saved

    def test_flag_triggers_verify(self, monkeypatch, capsys):
        monkeypatch.delenv("THREADLINE_VERIFY_CLIS", raising=False)
        with patch("pipeline.verify_llm_clis.verify_llm_clis") as mock_verify:
            with patch("pipeline.verify_llm_clis._providers_in_use", return_value=set()):
                self._run_main(["--verify-llm-clis", "--dry-run"])
        mock_verify.assert_called_once()

    def test_no_flag_skips_verify(self, monkeypatch):
        monkeypatch.delenv("THREADLINE_VERIFY_CLIS", raising=False)
        with patch("pipeline.verify_llm_clis.verify_llm_clis") as mock_verify:
            self._run_main(["--dry-run"])
        mock_verify.assert_not_called()

    def test_env_var_triggers_verify(self, monkeypatch):
        monkeypatch.setenv("THREADLINE_VERIFY_CLIS", "1")
        with patch("pipeline.verify_llm_clis.verify_llm_clis") as mock_verify:
            with patch("pipeline.verify_llm_clis._providers_in_use", return_value=set()):
                self._run_main(["--dry-run"])
        mock_verify.assert_called_once()

    def test_env_var_zero_skips_verify(self, monkeypatch):
        monkeypatch.setenv("THREADLINE_VERIFY_CLIS", "0")
        with patch("pipeline.verify_llm_clis.verify_llm_clis") as mock_verify:
            self._run_main(["--dry-run"])
        mock_verify.assert_not_called()
