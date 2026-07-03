"""
db.py — SQLite schema and connection layer for ThreadLine.

All pipeline stages use `get_conn()` to obtain a connection.
The database lives at `data/threadline.db` (gitignored).

Schema (v1):
  cases        — curated stalled-project cases
  papers       — ingested paper records
  capabilities — extracted capability records tied to a paper
  signals      — case↔capability correlation signals
  runs         — pipeline run history (observability)

Usage:
    from pipeline.db import get_conn, init_db
    init_db()          # idempotent — safe to call on every pipeline start
    with get_conn() as conn:
        conn.execute("SELECT * FROM cases")
"""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# THREADLINE_DB_PATH lets deployments (e.g. Render) point the SQLite file at a
# persistent-disk mount that is *separate* from the repo's data/ directory, so
# the JSON source files under data/ always come fresh from the deployed image
# while only the generated .db file persists across deploys/restarts. Falls
# back to the historical in-repo default when unset (local/dev/test usage).
_env_db_path = os.environ.get("THREADLINE_DB_PATH")
DB_PATH = Path(_env_db_path) if _env_db_path else ROOT / "data" / "threadline.db"

# ── schema ────────────────────────────────────────────────────────────────────

_SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS cases (
    id              TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    era             TEXT,
    status          TEXT DEFAULT 'stalled',
    score           INTEGER,
    from_field      TEXT,
    unlocks         TEXT,          -- JSON array of field names
    blurb           TEXT,
    then_text       TEXT,
    blocker         TEXT,
    blocker_type    TEXT,
    unlock          TEXT DEFAULT '',
    now             TEXT DEFAULT '',
    impact          TEXT,          -- JSON array of [stat, caption]
    diff            TEXT,          -- JSON array of [aspect, then, now]
    source_url      TEXT DEFAULT '',
    confidence      REAL,
    created_at      TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at      TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_cases_blocker_type ON cases(blocker_type);
CREATE INDEX IF NOT EXISTS idx_cases_from_field   ON cases(from_field);
CREATE INDEX IF NOT EXISTS idx_cases_score        ON cases(score DESC);

CREATE TABLE IF NOT EXISTS papers (
    id              TEXT PRIMARY KEY,   -- e.g. "arxiv:2606.12932v1"
    title           TEXT,
    abstract        TEXT,
    source          TEXT,               -- "arxiv", "semantic_scholar", etc.
    url             TEXT,
    published_date  TEXT,
    ingested_at     TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_papers_source ON papers(source);

CREATE TABLE IF NOT EXISTS capabilities (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id        TEXT REFERENCES papers(id) ON DELETE CASCADE,
    description     TEXT,
    blocker_classes TEXT,  -- JSON array of class ids
    maturity        REAL,
    confidence      REAL,
    field           TEXT,
    raw_json        TEXT,  -- full extracted JSON for reference
    created_at      TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_caps_paper_id ON capabilities(paper_id);

CREATE TABLE IF NOT EXISTS signals (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id              TEXT REFERENCES cases(id) ON DELETE CASCADE,
    paper_id             TEXT REFERENCES papers(id) ON DELETE SET NULL,
    headline             TEXT,
    delta                INTEGER,
    date_label           TEXT,          -- "JUN 13" display label
    channel              TEXT DEFAULT 'paper',
    provenance           TEXT DEFAULT 'pipeline',
    judge_score          REAL,
    extraction_confidence REAL,
    rationale            TEXT,
    mechanism            TEXT,
    match_source         TEXT,          -- "taxonomy", "semantic", "both"
    taxonomy_json        TEXT,          -- full taxonomy object as JSON
    sources_json         TEXT,          -- [{url, title, arxiv_id}] as JSON
    created_at           TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_signals_case_id   ON signals(case_id);
CREATE INDEX IF NOT EXISTS idx_signals_paper_id  ON signals(paper_id);
CREATE INDEX IF NOT EXISTS idx_signals_judge      ON signals(judge_score DESC);
CREATE INDEX IF NOT EXISTS idx_signals_provenance ON signals(provenance);

CREATE VIRTUAL TABLE IF NOT EXISTS cases_fts USING fts5(
    id UNINDEXED,
    title,
    blurb,
    blocker,
    then_text,
    content='cases',
    content_rowid='rowid'
);

CREATE TRIGGER IF NOT EXISTS cases_fts_insert AFTER INSERT ON cases BEGIN
    INSERT INTO cases_fts(rowid, id, title, blurb, blocker, then_text)
    VALUES (new.rowid, new.id, new.title, new.blurb, new.blocker, new.then_text);
END;

CREATE TRIGGER IF NOT EXISTS cases_fts_delete AFTER DELETE ON cases BEGIN
    INSERT INTO cases_fts(cases_fts, rowid, id, title, blurb, blocker, then_text)
    VALUES ('delete', old.rowid, old.id, old.title, old.blurb, old.blocker, old.then_text);
END;

CREATE TRIGGER IF NOT EXISTS cases_fts_update AFTER UPDATE ON cases BEGIN
    INSERT INTO cases_fts(cases_fts, rowid, id, title, blurb, blocker, then_text)
    VALUES ('delete', old.rowid, old.id, old.title, old.blurb, old.blocker, old.then_text);
    INSERT INTO cases_fts(rowid, id, title, blurb, blocker, then_text)
    VALUES (new.rowid, new.id, new.title, new.blurb, new.blocker, new.then_text);
END;

CREATE TABLE IF NOT EXISTS runs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    mode            TEXT,               -- "auto", "live", "dry-run"
    started_at      TEXT,
    finished_at     TEXT,
    status          TEXT DEFAULT 'running',   -- running | completed | failed
    cases_added     INTEGER DEFAULT 0,
    signals_added   INTEGER DEFAULT 0,
    papers_ingested INTEGER DEFAULT 0,
    caps_extracted  INTEGER DEFAULT 0,
    error_message   TEXT
);
"""


# ── connection ─────────────────────────────────────────────────────────────────

def get_conn(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    """Return a SQLite connection with row_factory and pragmas set."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA synchronous=NORMAL")  # safe with WAL
    return conn


@contextmanager
def conn_ctx(db_path: str | Path = DB_PATH):
    """Context manager: auto-commit on success, rollback on exception."""
    conn = get_conn(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: str | Path = DB_PATH) -> None:
    """Create all tables if they don't exist. Safe to call on every startup."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = get_conn(db_path)
    try:
        conn.executescript(_SCHEMA)
        conn.commit()
    finally:
        conn.close()
    print(f"[db] initialized {db_path}")


# ── helpers ────────────────────────────────────────────────────────────────────

def _j(v) -> str | None:
    """Serialize to JSON string, or None if falsy."""
    return json.dumps(v) if v is not None else None


def upsert_case(conn: sqlite3.Connection, rec: dict) -> None:
    """Insert or replace a case record."""
    conn.execute(
        """
        INSERT INTO cases (id, title, era, status, score, from_field, unlocks,
            blurb, then_text, blocker, blocker_type, unlock, now,
            impact, diff, source_url, confidence, updated_at)
        VALUES (:id, :title, :era, :status, :score, :from_field, :unlocks,
            :blurb, :then_text, :blocker, :blocker_type, :unlock, :now,
            :impact, :diff, :source_url, :confidence,
            strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title, era=excluded.era, status=excluded.status,
            score=excluded.score, from_field=excluded.from_field,
            unlocks=excluded.unlocks, blurb=excluded.blurb,
            then_text=excluded.then_text, blocker=excluded.blocker,
            blocker_type=excluded.blocker_type, unlock=excluded.unlock,
            now=excluded.now, impact=excluded.impact, diff=excluded.diff,
            source_url=excluded.source_url, confidence=excluded.confidence,
            updated_at=strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
        """,
        {
            "id": rec["id"],
            "title": rec.get("title", ""),
            "era": rec.get("era", ""),
            "status": rec.get("status", "stalled"),
            "score": rec.get("score"),
            "from_field": rec.get("from") or rec.get("field"),
            "unlocks": _j(rec.get("unlocks", [])),
            "blurb": rec.get("blurb") or rec.get("why_stalled", ""),
            "then_text": rec.get("then", ""),
            "blocker": rec.get("blocker", ""),
            "blocker_type": rec.get("blockerType", ""),
            "unlock": rec.get("unlock", ""),
            "now": rec.get("now", ""),
            "impact": _j(rec.get("impact", [])),
            "diff": _j(rec.get("diff", [])),
            "source_url": rec.get("source_url", ""),
            "confidence": rec.get("confidence"),
        },
    )


def upsert_paper(conn: sqlite3.Connection, rec: dict) -> None:
    """Insert or update a paper record.

    A real UPSERT (not INSERT OR IGNORE) so a paper's metadata can be enriched
    on a later rerun -- e.g. migrate.py's signals-import section stub-inserts
    a bare-bones paper record (blank abstract/published_date) before the same
    paper_id is ever ingested with full metadata via inbox/processed/extracted
    capabilities. Each column is guarded so a blank incoming value never
    clobbers existing good data (mirrors the COALESCE-based backfill pattern
    upsert_signal uses for paper_id): only a non-empty incoming value wins.
    """
    conn.execute(
        """
        INSERT INTO papers (id, title, abstract, source, url, published_date)
        VALUES (:id, :title, :abstract, :source, :url, :published_date)
        ON CONFLICT(id) DO UPDATE SET
            title=CASE WHEN excluded.title != '' THEN excluded.title ELSE papers.title END,
            abstract=CASE WHEN excluded.abstract != '' THEN excluded.abstract ELSE papers.abstract END,
            source=CASE WHEN excluded.source != '' THEN excluded.source ELSE papers.source END,
            url=CASE WHEN excluded.url != '' THEN excluded.url ELSE papers.url END,
            published_date=CASE WHEN excluded.published_date != '' THEN excluded.published_date ELSE papers.published_date END
        """,
        {
            "id": rec.get("id", ""),
            "title": rec.get("title", ""),
            "abstract": rec.get("abstract", rec.get("summary", "")),
            "source": rec.get("source", "arxiv"),
            "url": rec.get("url", rec.get("link", "")),
            "published_date": rec.get("published", ""),
        },
    )


def insert_capability(conn: sqlite3.Connection, paper_id: str, cap: dict) -> int:
    """Insert or update a capability, deduplicated on paper_id.

    extract.py produces exactly one capability object per paper (one
    source_id/paper -> one dict), so paper_id is the real natural key -- not
    (paper_id, description). Deduping on the description text as well would
    let a re-extraction with different wording (LLM non-determinism, a
    prompt/model change, or reprocessing after the paper re-enters
    inbox.json) slip past the lookup and insert a duplicate row instead of
    updating the existing one in place.
    """
    description = cap.get("capability", cap.get("description", ""))
    existing = conn.execute(
        "SELECT id FROM capabilities WHERE paper_id IS ?",
        (paper_id,),
    ).fetchone()
    params = {
        "paper_id": paper_id,
        "description": description,
        "blocker_classes": _j(cap.get("blocker_classes", [])),
        "maturity": cap.get("maturity"),
        "confidence": cap.get("confidence"),
        "field": cap.get("field", ""),
        "raw_json": json.dumps(cap),
    }
    if existing:
        conn.execute(
            """UPDATE capabilities SET description=:description,
               blocker_classes=:blocker_classes,
               maturity=:maturity, confidence=:confidence, field=:field,
               raw_json=:raw_json WHERE id=:id""",
            {**params, "id": existing["id"]},
        )
        return existing["id"]

    cur = conn.execute(
        """
        INSERT INTO capabilities (paper_id, description, blocker_classes, maturity,
            confidence, field, raw_json)
        VALUES (:paper_id, :description, :blocker_classes, :maturity,
            :confidence, :field, :raw_json)
        """,
        params,
    )
    return cur.lastrowid


def upsert_signal(conn: sqlite3.Connection, sig: dict, paper_id: str | None = None) -> int:
    """Insert or update a signal, deduplicated on (case_id, headline, paper_id).

    Runs unconditionally (not just for provenance=="pipeline") so seed signals
    and pipeline signals whose source paper couldn't be resolved (paper_id is
    None) are also deduplicated/updated on rerun instead of accumulating
    duplicate rows. SQLite's IS operator treats NULL as equal to NULL, so this
    also matches correctly when paper_id is None.

    If a signal was first migrated/correlated while its source paper couldn't
    be resolved (paper_id=None) and a later rerun resolves that paper, the
    exact-triple lookup above misses -- the dedup key now includes a real
    paper_id -- so we fall back to matching on (case_id, headline) with
    paper_id IS NULL and backfill paper_id onto that row instead of inserting
    a duplicate. The reverse case (an already-resolved paper_id changing to a
    *different* resolved id) is intentionally not merged -- that is a distinct
    anomaly, not a resolution event.
    """
    existing = conn.execute(
        "SELECT id FROM signals WHERE case_id IS ? AND headline IS ? AND paper_id IS ?",
        (sig.get("caseId"), sig.get("headline", ""), paper_id),
    ).fetchone()

    backfill_paper_id = False
    if not existing and paper_id is not None:
        existing = conn.execute(
            "SELECT id FROM signals WHERE case_id IS ? AND headline IS ? AND paper_id IS NULL",
            (sig.get("caseId"), sig.get("headline", "")),
        ).fetchone()
        if existing:
            backfill_paper_id = True

    if existing:
        # Update scores (and taxonomy/sources/channel) on re-run, and backfill
        # paper_id if this rerun resolved a previously-unresolved paper.
        conn.execute(
            """UPDATE signals SET judge_score=?, extraction_confidence=?,
               headline=?, delta=?, rationale=?, mechanism=?, match_source=?,
               taxonomy_json=?, sources_json=?, channel=?,
               paper_id=COALESCE(?, paper_id)
               WHERE id=?""",
            (
                sig.get("scores", {}).get("judge"),
                sig.get("scores", {}).get("extraction_confidence"),
                sig.get("headline", ""),
                sig.get("delta", 0),
                sig.get("rationale"),
                sig.get("mechanism"),
                sig.get("match_source"),
                _j(sig.get("taxonomy")),
                _j(sig.get("sources", [])),
                sig.get("channel", "paper"),
                paper_id if backfill_paper_id else None,
                existing["id"],
            ),
        )
        return existing["id"]

    cur = conn.execute(
        """
        INSERT INTO signals (case_id, paper_id, headline, delta, date_label,
            channel, provenance, judge_score, extraction_confidence,
            rationale, mechanism, match_source, taxonomy_json, sources_json)
        VALUES (:case_id, :paper_id, :headline, :delta, :date_label,
            :channel, :provenance, :judge_score, :extraction_confidence,
            :rationale, :mechanism, :match_source, :taxonomy_json, :sources_json)
        """,
        {
            "case_id": sig.get("caseId"),
            "paper_id": paper_id,
            "headline": sig.get("headline", ""),
            "delta": sig.get("delta", 0),
            "date_label": sig.get("date", ""),
            "channel": sig.get("channel", "paper"),
            "provenance": sig.get("provenance", "pipeline"),
            "judge_score": sig.get("scores", {}).get("judge"),
            "extraction_confidence": sig.get("scores", {}).get("extraction_confidence"),
            "rationale": sig.get("rationale"),
            "mechanism": sig.get("mechanism"),
            "match_source": sig.get("match_source"),
            "taxonomy_json": _j(sig.get("taxonomy")),
            "sources_json": _j(sig.get("sources", [])),
        },
    )
    return cur.lastrowid


def start_run(conn: sqlite3.Connection, mode: str) -> int:
    """Record a pipeline run start; return the run id."""
    cur = conn.execute(
        "INSERT INTO runs (mode, started_at) VALUES (?, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))",
        (mode,),
    )
    conn.commit()
    return cur.lastrowid


def finish_run(
    conn: sqlite3.Connection,
    run_id: int,
    *,
    cases_added: int = 0,
    signals_added: int = 0,
    papers_ingested: int = 0,
    caps_extracted: int = 0,
    status: str = "completed",
    error: str | None = None,
) -> None:
    conn.execute(
        """UPDATE runs SET finished_at=strftime('%Y-%m-%dT%H:%M:%SZ', 'now'),
           status=?, cases_added=?, signals_added=?, papers_ingested=?,
           caps_extracted=?, error_message=?
           WHERE id=?""",
        (status, cases_added, signals_added, papers_ingested, caps_extracted, error, run_id),
    )
    conn.commit()


if __name__ == "__main__":
    init_db()
