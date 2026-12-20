import json
from pathlib import Path

from pipeline import db, derive_status, migrate


def test_count_sources_not_seed_notes_fixtures_or_duplicate_extractions():
    signals = json.loads((Path(__file__).parents[1] / "data/signals.json").read_text())
    counts = derive_status.evidence_counts(signals)
    assert sum(counts.values()) == 75
    assert derive_status.evidence_counts(signals * 2) == counts
    assert not derive_status.evidence_counts([
        {"caseId": "a", "sources": [{"url": "https://example.org/x"}]},
        {"caseId": "a", "sources": [{"url": "https://arxiv.org", "arxiv_id": "fix.0002"}]},
        {"caseId": "b", "provenance": "seed", "sources": []},
    ])


def test_migration_preserves_mined_schema_and_repeated_source_records(tmp_path, monkeypatch):
    monkeypatch.setattr(migrate, "DATA", tmp_path)
    mined = {"id": "x", "title": "A case", "field": "Energy", "impactScore": 44,
             "why_stalled": "A specific technical problem", "source_page": "Page"}
    source = {"title": "Paper", "arxiv_id": "123", "url": "https://arxiv.org/abs/123"}
    cap = {"source_id": "123", "source_title": "Paper", "capability": "An approach"}
    rows = [{"caseId": "x", "headline": title, "sources": [source], "provenance": "pipeline"}
            for title in ("First", "Second")]
    rows.append({"caseId": "x", "headline": "A seed note", "sources": [], "provenance": "seed"})
    for name, payload in [("cases", [mined]), ("signals", rows),
                          ("processed_capabilities", [cap]), ("extracted_capabilities", [cap])]:
        (tmp_path / f"{name}.json").write_text(json.dumps(payload))
    path = tmp_path / "test.db"
    for _ in range(2):
        migrate.run(path)
        with db.conn_ctx(path) as conn:
            case = conn.execute("SELECT * FROM cases").fetchone()
            assert case["from_field"] == mined["field"]
            assert case["score"] == mined["impactScore"]
            assert case["blocker"] == mined["why_stalled"]
            assert case["source_page"] == "Page"
            assert conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0] == 3
            assert conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0] == 1
            assert conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0] == 1
