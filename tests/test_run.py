from __future__ import annotations

import pipeline.run as run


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
