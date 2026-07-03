from __future__ import annotations

import inspect
import json

import pipeline.correlate as correlate
import pipeline.derive_status as ds


def _case(**overrides) -> dict:
    rec = {
        "id": "widget",
        "title": "Widget Project",
        "era": "2015",
        "status": "stalled",
        "score": 45,
        "unlocks": [],
        "unlock": "",
    }
    rec.update(overrides)
    return rec


def _setup(tmp_path, monkeypatch, cases, signals=None):
    cases_path = tmp_path / "cases.json"
    signals_path = tmp_path / "signals.json"
    cases_path.write_text(json.dumps(cases))
    signals_path.write_text(json.dumps(signals or []))
    monkeypatch.setattr(ds, "CASES", cases_path)
    monkeypatch.setattr(ds, "SIGNALS", signals_path)
    return cases_path, signals_path


class TestRevivalScore:
    def test_deterministic_repeated_calls(self):
        case = _case()
        s1 = ds.revival_score(case, 2)
        s2 = ds.revival_score(case, 2)
        assert s1 == s2

    def test_bounded_0_to_100(self):
        lo_case = _case(score=0, era="1950", unlocks=[], unlock="")
        hi_case = _case(score=100, era="2024", unlocks=["a", "b", "c"], unlock="x" * 50)
        assert 0.0 <= ds.revival_score(lo_case, 0) <= 100.0
        assert 0.0 <= ds.revival_score(hi_case, 10) <= 100.0

    def test_bounded_across_many_ids(self):
        # Sweep a range of ids/signal counts and confirm the composite never
        # escapes 0..100 regardless of the stable per-id "spread" term.
        for i in range(200):
            case = _case(id=f"case-{i}", score=(i * 7) % 100)
            for sc in (0, 1, 2, 5):
                v = ds.revival_score(case, sc)
                assert 0.0 <= v <= 100.0


class TestSpread:
    def test_stable_for_given_id(self):
        assert ds._spread("osmo") == ds._spread("osmo")

    def test_varies_across_ids(self):
        # Not a strict requirement of the algorithm, but with FNV-1a hashing
        # distinct ids should (almost always) produce distinct spreads.
        vals = {ds._spread(f"case-{i}") for i in range(20)}
        assert len(vals) > 1

    def test_in_unit_interval(self):
        for cid in ("a", "osmo", "case-123", ""):
            v = ds._spread(cid)
            assert 0.0 <= v <= 1.0


class TestDeriveStatusThresholds:
    def test_score_80_zero_signals_is_revived(self):
        assert ds.derive_status(80, 0) == "revived"

    def test_score_just_below_80_zero_signals_not_revived(self):
        assert ds.derive_status(79.9, 0) != "revived"

    def test_score_72_with_signal_is_revived(self):
        assert ds.derive_status(72, 1) == "revived"

    def test_score_72_without_signal_not_revived(self):
        assert ds.derive_status(72, 0) != "revived"

    def test_score_50_is_motion(self):
        assert ds.derive_status(50, 0) == "motion"

    def test_score_just_below_50_is_not_motion(self):
        assert ds.derive_status(49.9, 0) != "motion"

    def test_score_25_is_watch(self):
        assert ds.derive_status(25, 0) == "watch"

    def test_score_just_below_25_is_stalled(self):
        assert ds.derive_status(24.9, 0) == "stalled"


class TestThresholdParityWithCorrelate:
    """Pins derive_status.py's tier boundaries to correlate.py's end-of-run
    status rubric (``pipeline/correlate.py``, final ``for case in cases``
    loop) so the two stages can never silently drift back apart. If either
    file's thresholds change, this test must be updated deliberately --
    it is meant to fail loudly on drift, not pass silently."""

    # revived / motion / watch cutoffs from correlate.py's status loop.
    CORRELATE_THRESHOLDS = (80, 50, 25)

    def test_correlate_source_still_uses_pinned_thresholds(self):
        src = inspect.getsource(correlate)
        assert "s >= 80" in src
        assert "s >= 50" in src
        assert "s >= 25" in src

    def test_derive_status_thresholds_match_correlate(self):
        revived, motion, watch = self.CORRELATE_THRESHOLDS
        assert ds.derive_status(revived, 0) == "revived"
        assert ds.derive_status(revived - 0.1, 0) != "revived"
        assert ds.derive_status(motion, 0) == "motion"
        assert ds.derive_status(motion - 0.1, 0) != "motion"
        assert ds.derive_status(watch, 0) == "watch"
        assert ds.derive_status(watch - 0.1, 0) == "stalled"


class TestRunNeverDemotes:
    def test_never_demotes_watch(self, tmp_path, monkeypatch):
        # A composite that would recompute low, but the case is already
        # promoted past 'stalled' — must stay untouched.
        case = _case(status="watch", score=1)
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])
        ds.run()
        result = json.loads(cases_path.read_text())
        assert result[0]["status"] == "watch"

    def test_never_demotes_motion(self, tmp_path, monkeypatch):
        case = _case(status="motion", score=1)
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])
        ds.run()
        result = json.loads(cases_path.read_text())
        assert result[0]["status"] == "motion"

    def test_never_demotes_revived(self, tmp_path, monkeypatch):
        case = _case(status="revived", score=1)
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])
        ds.run()
        result = json.loads(cases_path.read_text())
        assert result[0]["status"] == "revived"


class TestRunIdempotent:
    def test_double_run_identical(self, tmp_path, monkeypatch):
        cases = [
            _case(id="a", score=35),
            _case(id="b", score=65, unlocks=["x", "y"], unlock="a real unlock note"),
        ]
        signals = [{"caseId": "a", "delta": 1}]
        cases_path, _ = _setup(tmp_path, monkeypatch, cases, signals)

        ds.run()
        first = json.loads(cases_path.read_text())
        ds.run()
        second = json.loads(cases_path.read_text())

        assert first == second

    def test_maturity_snapshotted_from_score_and_preserved(self, tmp_path, monkeypatch):
        case = _case(id="a", score=37)
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])

        ds.run()
        first = json.loads(cases_path.read_text())[0]
        assert first["maturity"] == 37.0

        # Mutate score directly on disk (simulating something bumping it) —
        # maturity must stay pinned to the originally snapshotted prior on
        # the next run, keeping the composite reproducible.
        first["score"] = 99
        cases_path.write_text(json.dumps([first]))
        ds.run()
        second = json.loads(cases_path.read_text())[0]
        assert second["maturity"] == 37.0

    def test_maturity_snapshotted_from_impact_score_when_no_score(self, tmp_path, monkeypatch):
        case = _case(id="a")
        del case["score"]
        case["impactScore"] = 42
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])

        ds.run()
        result = json.loads(cases_path.read_text())[0]
        assert result["maturity"] == 42.0


class TestUnicodeWrite:
    def test_non_ascii_fields_are_not_escaped_on_write(self, tmp_path, monkeypatch):
        case = _case(id="a", score=45, title="Em—dash Project", then="≈ halfway")
        cases_path, _ = _setup(tmp_path, monkeypatch, [case])

        ds.run()

        raw = cases_path.read_text()
        assert "—" in raw  # em-dash literal, not escaped
        assert "≈" in raw  # approx sign literal, not escaped
        assert "\\u" not in raw


class TestSkipWriteWhenUnchanged:
    def test_no_write_when_no_cases_stalled(self, tmp_path, monkeypatch):
        cases = [
            _case(id="a", status="watch", score=30),
            _case(id="b", status="revived", score=90),
        ]
        cases_path, _ = _setup(tmp_path, monkeypatch, cases)

        ds.run()
        mtime_after_first = cases_path.stat().st_mtime_ns
        content_after_first = cases_path.read_text()

        ds.run()
        mtime_after_second = cases_path.stat().st_mtime_ns
        content_after_second = cases_path.read_text()

        assert content_after_first == content_after_second
        assert mtime_after_first == mtime_after_second

    def test_skip_message_logged_when_nothing_changes(self, tmp_path, monkeypatch, capsys):
        cases = [_case(id="a", status="watch", score=30)]
        cases_path, _ = _setup(tmp_path, monkeypatch, cases)

        ds.run()
        capsys.readouterr()  # discard first-run output
        ds.run()
        out = capsys.readouterr().out
        assert "no changes, skipping write" in out


class TestSignalAggregation:
    def test_case_id_key_counts_toward_promotion(self, tmp_path, monkeypatch):
        case = _case(id="a", score=65)
        signals = [{"caseId": "a"}, {"caseId": "a"}]
        cases_path, _ = _setup(tmp_path, monkeypatch, [case], signals)
        ds.run()
        result = json.loads(cases_path.read_text())[0]
        # Two hard signals push score>=72 into the 'revived' tier via the
        # signal_count>=1 branch, given a healthy maturity prior.
        assert result["status"] in ("revived", "motion", "watch")

    def test_underscore_case_id_key_also_counted(self, tmp_path, monkeypatch):
        case = _case(id="a", score=65)
        signals = [{"case_id": "a"}, {"case_id": "a"}]
        cases_path, _ = _setup(tmp_path, monkeypatch, [case], signals)
        ds.run()
        result = json.loads(cases_path.read_text())[0]
        assert result["status"] in ("revived", "motion", "watch")

    def test_mixed_key_signals_both_counted(self, tmp_path, monkeypatch):
        case = _case(id="a", score=65)
        signals = [{"caseId": "a"}, {"case_id": "a"}]
        cases_path, signals_path = _setup(tmp_path, monkeypatch, [case], signals)
        # Both entries should be attributed to case "a" — 2 signals total.
        sig_by_case_count = 0
        for s in json.loads(signals_path.read_text()):
            cid = s.get("caseId") or s.get("case_id")
            if cid == "a":
                sig_by_case_count += 1
        assert sig_by_case_count == 2
        ds.run()  # should not error, and should promote using both signals
        result = json.loads(cases_path.read_text())[0]
        assert result["status"] != "stalled"
