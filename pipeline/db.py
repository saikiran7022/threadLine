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
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "threadline.db"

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
    source_page     TEXT,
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
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(cases)")}
        if "source_page" not in columns:
            conn.execute("ALTER TABLE cases ADD COLUMN source_page TEXT")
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
            impact, diff, source_url, source_page, confidence, updated_at)
        VALUES (:id, :title, :era, :status, :score, :from_field, :unlocks,
            :blurb, :then_text, :blocker, :blocker_type, :unlock, :now,
            :impact, :diff, :source_url, :source_page, :confidence,
            strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title, era=excluded.era, status=excluded.status,
            score=excluded.score, from_field=excluded.from_field,
            unlocks=excluded.unlocks, blurb=excluded.blurb,
            then_text=excluded.then_text, blocker=excluded.blocker,
            blocker_type=excluded.blocker_type, unlock=excluded.unlock,
            now=excluded.now, impact=excluded.impact, diff=excluded.diff,
            source_url=excluded.source_url, source_page=excluded.source_page,
            confidence=excluded.confidence,
            updated_at=strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
        """,
        {
            "id": rec["id"],
            "title": rec.get("title", ""),
            "era": rec.get("era") or rec.get("stalled", ""),
            "status": rec.get("status", "stalled"),
            "score": rec.get("score") if rec.get("score") is not None else rec.get("impactScore"),
            "from_field": rec.get("from") or rec.get("field"),
            "unlocks": _j(rec.get("unlocks", [])),
            "blurb": rec.get("blurb", ""),
            "then_text": rec.get("then", ""),
            "blocker": rec.get("blocker") or rec.get("why_stalled", ""),
            "blocker_type": rec.get("blockerType", ""),
            "unlock": rec.get("unlock", ""),
            "now": rec.get("now", ""),
            "impact": _j(rec.get("impact", [])),
            "diff": _j(rec.get("diff", [])),
            "source_url": rec.get("source_url", ""),
            "source_page": rec.get("source_page"),
            "confidence": rec.get("confidence"),
        },
    )


def upsert_paper(conn: sqlite3.Connection, rec: dict) -> None:
    """Insert or ignore a paper record."""
    conn.execute(
        """
        INSERT OR IGNORE INTO papers (id, title, abstract, source, url, published_date)
        VALUES (:id, :title, :abstract, :source, :url, :published_date)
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
    """Insert a capability and return its rowid."""
    cur = conn.execute(
        """
        INSERT INTO capabilities (paper_id, description, blocker_classes, maturity,
            confidence, field, raw_json)
        VALUES (:paper_id, :description, :blocker_classes, :maturity,
            :confidence, :field, :raw_json)
        """,
        {
            "paper_id": paper_id,
            "description": cap.get("capability", cap.get("description", "")),
            "blocker_classes": _j(cap.get("blocker_classes", [])),
            "maturity": cap.get("maturity"),
            "confidence": cap.get("confidence"),
            "field": cap.get("field", ""),
            "raw_json": json.dumps(cap),
        },
    )
    return cur.lastrowid


def upsert_signal(conn: sqlite3.Connection, sig: dict, paper_id: str | None = None) -> int:
    """Keep distinct extractions per paper; reruns update even sourceless seeds."""
    existing = conn.execute(
        "SELECT id FROM signals WHERE case_id=? AND paper_id IS ? AND headline=?",
        (sig.get("caseId"), paper_id, sig.get("headline", "")),
    ).fetchone()
    cur = conn.execute(
        """
        INSERT INTO signals (id, case_id, paper_id, headline, delta, date_label,
            channel, provenance, judge_score, extraction_confidence,
            rationale, mechanism, match_source, taxonomy_json, sources_json)
        VALUES (:id, :case_id, :paper_id, :headline, :delta, :date_label,
            :channel, :provenance, :judge_score, :extraction_confidence,
            :rationale, :mechanism, :match_source, :taxonomy_json, :sources_json)
        ON CONFLICT(id) DO UPDATE SET
            delta=excluded.delta, date_label=excluded.date_label,
            channel=excluded.channel, provenance=excluded.provenance,
            judge_score=excluded.judge_score, extraction_confidence=excluded.extraction_confidence,
            rationale=excluded.rationale, mechanism=excluded.mechanism,
            match_source=excluded.match_source, taxonomy_json=excluded.taxonomy_json,
            sources_json=excluded.sources_json
        RETURNING id
        """,
        {
            "id": existing["id"] if existing else None,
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
    return cur.fetchone()["id"]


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
