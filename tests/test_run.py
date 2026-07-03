from __future__ import annotations

from pathlib import Path

import pytest

import pipeline.run as run
from pipeline import ingest_cases as real_ingest_cases


class _Recorder:
    """Stand-in for a pipeline stage module: records every call to `run`
    (or any other named method) so tests can assert on call arguments
    without touching real ingest/extract/correlate/etc modules."""

    def __init__(self):
        self.calls = {}

    def _record(self, name, args, kwargs):
        self.calls.setdefault(name, []).append((args, kwargs))

    def __getattr__(self, name):
        def _fn(*args, **kwargs):
            self._record(name, args, kwargs)
            return None
        return _fn

    def called(self, name) -> bool:
        return name in self.calls

    def call_kwargs(self, name, idx=0):
        return self.calls[name][idx][1]

    def call_args(self, name, idx=0):
        return self.calls[name][idx][0]


def _patch_all_stages(monkeypatch):
    fakes = {
        "ingest": _Recorder(),
        "ingest_cases": _Recorder(),
        "extract": _Recorder(),
        "correlate": _Recorder(),
        "derive_status": _Recorder(),
        "build_site": _Recorder(),
        "_auto_accept": _Recorder(),
    }
    for name, fake in fakes.items():
        monkeypatch.setattr(run, name, fake)
    return fakes


def _run_main(monkeypatch, argv):
    monkeypatch.setattr("sys.argv", ["run.py"] + argv)
    run.main()


class TestBasicFlagPlumbing:
    def test_no_ingest_skips_ingest_run(self, monkeypatch, capsys):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--dry-run", "--no-ingest"])
        assert not fakes["ingest"].called("run")
        assert fakes["extract"].called("run")

    def test_dry_run_passes_through_to_extract_and_correlate(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--dry-run"])
        assert fakes["ingest"].call_kwargs("run")["dry_run"] is True
        assert fakes["extract"].call_kwargs("run")["dry_run"] is True
        assert fakes["derive_status"].call_kwargs("run")["dry_run"] is True
        # --judge not passed, and dry_run forces use_judge False regardless
        assert fakes["correlate"].call_kwargs("run")["use_judge"] is False

    def test_dry_run_skips_cases_mining(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--dry-run", "--cases"])
        assert not fakes["ingest_cases"].called("run")

    def test_dry_run_skips_cases_github_mining(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--dry-run", "--cases-github"])
        assert not fakes["ingest_cases"].called("run_from_seed")

    def test_extract_and_judge_workers_forwarded(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(
            monkeypatch,
            ["--dry-run", "--extract-workers", "8", "--judge", "--judge-workers", "3"],
        )
        assert fakes["extract"].call_kwargs("run")["extract_workers"] == 8
        assert fakes["correlate"].call_kwargs("run")["judge_workers"] == 3

    def test_judge_flag_without_dry_run_enables_use_judge(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--no-ingest", "--judge"])
        assert fakes["correlate"].call_kwargs("run")["use_judge"] is True

    def test_cases_github_calls_run_from_seed_with_expected_seed_file(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--no-ingest", "--cases-github", "--seed-workers", "6"])
        assert fakes["ingest_cases"].called("run_from_seed")
        args, kwargs = fakes["ingest_cases"].calls["run_from_seed"][0]
        seed_file = kwargs.get("seed_file") if "seed_file" in kwargs else args[0]
        assert seed_file == str(run.DATA_DIR / "seed_cancelled_programs.json")
        assert kwargs.get("seed_workers") == 6

    def test_cases_mining_runs_before_extract_in_manual_flow(self, monkeypatch):
        # Regression: case mining must happen before extract/correlate/derive_status
        # /build_site so freshly mined cases flow through this same invocation.
        fakes = _patch_all_stages(monkeypatch)
        order = []
        monkeypatch.setattr(fakes["ingest_cases"], "run", lambda *a, **k: order.append("cases"))
        monkeypatch.setattr(fakes["extract"], "run", lambda *a, **k: order.append("extract"))
        monkeypatch.setattr(fakes["derive_status"], "run", lambda *a, **k: order.append("derive_status"))
        monkeypatch.setattr(fakes["build_site"], "run", lambda *a, **k: order.append("build_site"))
        _run_main(monkeypatch, ["--no-ingest", "--cases"])
        assert order == ["cases", "extract", "derive_status", "build_site"]


class TestAutoDispatch:
    def test_auto_dispatches_to_run_auto(self, monkeypatch):
        called = {}

        def fake_run_auto(a, sources_filter):
            called["a"] = a
            called["sources_filter"] = sources_filter

        monkeypatch.setattr(run, "_run_auto", fake_run_auto)
        _run_main(monkeypatch, ["--auto", "--auto-threshold", "0.7", "--accept-all", "--case-sources"])
        assert "a" in called
        assert called["a"].auto_threshold == 0.7
        assert called["a"].accept_all is True
        assert called["a"].case_sources is True

    def test_auto_with_dry_run_does_not_dispatch_to_run_auto(self, monkeypatch):
        # `_run_auto` is only invoked for live runs (a.auto and not a.dry_run).
        fakes = _patch_all_stages(monkeypatch)
        called = {"hit": False}
        monkeypatch.setattr(run, "_run_auto", lambda a, sf: called.__setitem__("hit", True))
        _run_main(monkeypatch, ["--auto", "--dry-run"])
        assert called["hit"] is False

    def test_auto_forwards_threshold_and_accept_all_to_auto_accept(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto", "--auto-threshold", "0.8", "--accept-all"])
        kwargs = fakes["_auto_accept"].call_kwargs("run")
        assert kwargs["threshold"] == 0.8
        assert kwargs["accept_all"] is True

    def test_auto_forwards_case_sources_to_run_from_case_sources(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto", "--case-sources", "--seed-workers", "2"])
        assert fakes["ingest_cases"].called("run_from_case_sources")
        kwargs = fakes["ingest_cases"].call_kwargs("run_from_case_sources")
        assert kwargs["seed_workers"] == 2

    def test_auto_without_case_sources_skips_run_from_case_sources(self, monkeypatch):
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto"])
        assert not fakes["ingest_cases"].called("run_from_case_sources")

    def test_auto_no_ingest_skips_ingest_run_but_runs_rest_of_pipeline(self, monkeypatch):
        # Regression: `--auto --no-ingest` must honor --no-ingest the same way
        # the manual flow does, instead of silently re-fetching papers.
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto", "--no-ingest"])
        assert not fakes["ingest"].called("run")
        assert fakes["_auto_accept"].called("run")
        assert fakes["extract"].called("run")
        assert fakes["correlate"].called("run")
        assert fakes["derive_status"].called("run")
        assert fakes["build_site"].called("run")

    def test_auto_no_ingest_also_skips_case_mining_stages(self, monkeypatch):
        # Regression: --no-ingest must skip Stage 1 (Wikipedia BFS) and
        # Stage 1b (seed-file mining, which invokes an LLM dedup call per
        # candidate) too, not just Stage 3 paper ingest -- otherwise
        # "--auto --no-ingest" still pays for a full case-mining crawl on
        # every invocation despite the flag's documented "skip ingest,
        # re-run extract/correlate only" contract.
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto", "--no-ingest"])
        assert not fakes["ingest_cases"].called("run")
        assert not fakes["ingest_cases"].called("run_from_seed")

    def test_auto_without_no_ingest_still_runs_case_mining_stages(self, monkeypatch):
        # Contrast case: plain --auto (no --no-ingest) must still mine cases.
        fakes = _patch_all_stages(monkeypatch)
        _run_main(monkeypatch, ["--auto"])
        assert fakes["ingest_cases"].called("run")
        assert fakes["ingest_cases"].called("run_from_seed")


class TestSeedFileDiscovery:
    """Regression tests for _run_auto's Stage 1b seed-file selection.

    _run_auto used to hardcode a 7-entry seed_files list of which only one
    (seed_cancelled_programs.json) actually existed on disk; the other six
    were never created, and 25 real seed_*.json files added later were never
    added to the list. The fix discovers every seed_*.json under DATA_DIR at
    run time instead of hardcoding names.
    """

    def test_auto_seed_stage_mines_every_seed_file_present_in_data_dir(self, monkeypatch, tmp_path):
        # Note: intentionally not passing --no-ingest here — that flag now
        # skips the seed-mining stage entirely (see TestAutoDispatch), so
        # this discovery test must exercise plain --auto. All stages are
        # faked out by _patch_all_stages, so this stays fully offline.
        fakes = _patch_all_stages(monkeypatch)
        seed_names = ["seed_alpha.json", "seed_beta.json", "seed_gamma.json"]
        for name in seed_names:
            (tmp_path / name).write_text("[]")
        (tmp_path / "not_a_seed.json").write_text("[]")
        (tmp_path / "seed_readme.txt").write_text("not json, wrong suffix")
        monkeypatch.setattr(run, "DATA_DIR", tmp_path)

        _run_main(monkeypatch, ["--auto"])

        assert fakes["ingest_cases"].called("run_from_seed")
        seeded = set()
        for args, kwargs in fakes["ingest_cases"].calls["run_from_seed"]:
            path = kwargs.get("seed_file") if "seed_file" in kwargs else args[0]
            seeded.add(Path(path).name)
        assert seeded == set(seed_names)

    def test_auto_seed_stage_handles_no_seed_files_gracefully(self, monkeypatch, tmp_path):
        fakes = _patch_all_stages(monkeypatch)
        monkeypatch.setattr(run, "DATA_DIR", tmp_path)
        _run_main(monkeypatch, ["--auto"])
        assert not fakes["ingest_cases"].called("run_from_seed")

    def test_real_data_dir_seed_files_all_resolve_to_existing_files(self):
        # Sanity check against the real repo data/ directory: every file the
        # glob would pick up must actually exist (trivially true for a glob,
        # but this also guards against DATA_DIR pointing somewhere unexpected).
        seed_files = sorted(run.DATA_DIR.glob("seed_*.json"))
        assert len(seed_files) > 0
        assert all(sf.exists() for sf in seed_files)
        # The previously-hardcoded (and mostly nonexistent) seed file names
        # must no longer be required for the real seed set to be discovered.
        assert any(sf.name == "seed_cancelled_programs.json" for sf in seed_files)


class TestCaseSourcesGuard:
    """Regression tests for the --case-sources dangling-reference bug.

    ingest_cases.run_from_case_sources is called by _run_auto when
    --case-sources is set, but it has never been implemented anywhere in the
    repo. The all-mocked test suite previously masked this because
    _Recorder's __getattr__ answers `hasattr()` as True for *any* name. These
    tests use the real ingest_cases module (or an explicit stand-in without a
    catch-all __getattr__) so the missing attribute can't hide.
    """

    def test_ingest_cases_module_lacks_run_from_case_sources(self):
        assert not hasattr(real_ingest_cases, "run_from_case_sources")

    def test_auto_case_sources_fails_fast_with_clear_error_instead_of_attributeerror(
        self, monkeypatch
    ):
        fakes = _patch_all_stages(monkeypatch)
        # Swap in the real (unimplemented) ingest_cases module for this one
        # check, stubbing out only the calls _run_auto makes before Stage 1c
        # so no real Wikipedia/seed-file work happens. Note: --no-ingest is
        # intentionally NOT passed here -- it now skips Stage 1c entirely
        # (see TestAutoDispatch), so this guard must be exercised via the
        # acquisition-stages path; paper ingest (run.ingest) stays faked by
        # _patch_all_stages so this remains fully offline.
        monkeypatch.setattr(run, "ingest_cases", real_ingest_cases)
        monkeypatch.setattr(real_ingest_cases, "run", lambda *a, **k: None)
        monkeypatch.setattr(real_ingest_cases, "run_from_seed", lambda *a, **k: None)

        with pytest.raises(NotImplementedError):
            _run_main(monkeypatch, ["--auto", "--case-sources"])
