"""
api/main.py — ThreadLine FastAPI server.

Serves case, signal, capability, and taxonomy data from SQLite.
Replaces the static `site/data.js` bundle for large datasets.

Run locally:
    uvicorn api.main:app --reload --port 8000

Deploy (Render / Railway / Fly.io):
    see render.yaml / Dockerfile at repo root

Endpoints:
    GET /health
    GET /stats
    GET /taxonomy
    GET /cases                  ?page=1&per_page=50&field=X&blocker_type=Y&q=search
    GET /cases/{id}
    GET /signals                ?page=1&per_page=100&case_id=X&min_score=0.5&provenance=pipeline
    GET /runs                   (pipeline run history)
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
# THREADLINE_DB_PATH lets deployments (e.g. Render) point the SQLite file at a
# persistent-disk mount kept separate from the repo's data/ directory -- see
# pipeline/db.py's DB_PATH for the full rationale. Falls back to the
# historical in-repo default when unset.
_env_db_path = os.environ.get("THREADLINE_DB_PATH")
DB_PATH = Path(_env_db_path) if _env_db_path else DATA / "threadline.db"
TAXONOMY_PATH = ROOT / "taxonomy.json"
FIELDS_PATH = DATA / "fields.json"

app = FastAPI(
    title="ThreadLine API",
    description="Connects stalled science/engineering projects to new paper capabilities.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your Pages domain in production
    allow_methods=["GET"],
    allow_headers=["*"],
)


# ── DB helper ──────────────────────────────────────────────────────────────────

def _get_db() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Database not initialized. Run: python -m pipeline.migrate",
        )
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    # Deserialize JSON-encoded columns
    for key in ("unlocks", "impact", "diff", "taxonomy_json", "sources_json", "blocker_classes"):
        if key in d and d[key] and isinstance(d[key], str):
            try:
                d[key] = json.loads(d[key])
            except (json.JSONDecodeError, TypeError):
                pass
    return d


def _fts_query(q: str) -> str:
    """Turn free-text user input into a safe FTS5 MATCH query.

    FTS5's MATCH operand has its own query syntax (boolean operators,
    column filters, NEAR(), hyphen-prefixed NOT tokens, unterminated quotes,
    bare `*`, ...) that ordinary search-box input can accidentally trigger,
    raising sqlite3.OperationalError. Wrap each whitespace-separated token in
    double quotes so it is always treated as a literal phrase; embedded quotes
    are escaped by doubling per FTS5 string-literal syntax.
    """
    tokens = q.split()
    return " ".join('"' + tok.replace('"', '""') + '"' for tok in tokens)


def _reshape_signal(d: dict) -> dict:
    """Reshape a raw signals-row dict (DB column names) into the API-facing
    signal schema shared by GET /signals and the embedded `signals` list in
    GET /cases/{id}: caseId, date, scores={judge, extraction_confidence},
    taxonomy (parsed), sources (parsed). Mutates and returns `d`.
    """
    d["caseId"] = d.pop("case_id", None)
    d["date"] = d.pop("date_label", None)
    d["scores"] = {
        "judge": d.pop("judge_score", None),
        "extraction_confidence": d.pop("extraction_confidence", None),
    }
    d["taxonomy"] = d.pop("taxonomy_json", {}) or {}
    d["sources"] = d.pop("sources_json", []) or []
    return d


def _paginate(total: int, page: int, per_page: int) -> dict:
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": max(1, (total + per_page - 1) // per_page),
    }


# ── endpoints ──────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    db_ok = DB_PATH.exists()
    return {"status": "ok" if db_ok else "degraded", "db": str(DB_PATH), "db_exists": db_ok}


@app.get("/stats")
def stats():
    conn = _get_db()
    try:
        n_cases    = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
        n_signals  = conn.execute("SELECT COUNT(*) FROM signals").fetchone()[0]
        n_papers   = conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        n_caps     = conn.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0]
        last_run   = conn.execute(
            "SELECT started_at, status, cases_added, signals_added FROM runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return {
            "cases": n_cases,
            "signals": n_signals,
            "papers": n_papers,
            "capabilities": n_caps,
            "last_run": dict(last_run) if last_run else None,
        }
    finally:
        conn.close()


@app.get("/taxonomy")
def taxonomy():
    if TAXONOMY_PATH.exists():
        return json.loads(TAXONOMY_PATH.read_text())
    raise HTTPException(status_code=404, detail="taxonomy.json not found")


@app.get("/fields")
def fields():
    if FIELDS_PATH.exists():
        return json.loads(FIELDS_PATH.read_text())
    raise HTTPException(status_code=404, detail="fields.json not found")


@app.get("/cases")
def list_cases(
    page: int = Query(1, ge=1, le=10_000_000),
    per_page: int = Query(50, ge=1, le=200),
    field: str | None = Query(None, description="Filter by from_field"),
    blocker_type: str | None = Query(None, description="Filter by blocker_type"),
    q: str | None = Query(None, description="Full-text search (title, blurb, blocker)"),
    min_score: int | None = Query(None, description="Min revival score"),
):
    conn = _get_db()
    try:
        where_clauses: list[str] = []
        params: list[Any] = []

        if field:
            where_clauses.append("c.from_field = ?")
            params.append(field)
        if blocker_type:
            where_clauses.append("c.blocker_type = ?")
            params.append(blocker_type)
        if min_score is not None:
            where_clauses.append("c.score >= ?")
            params.append(min_score)

        offset = (page - 1) * per_page

        if q:
            # FTS5 search — sanitize to a literal-phrase query so operator-like
            # user input (hyphens, AND/OR/NOT, NEAR(), stray *, unterminated
            # quotes, ...) can't raise sqlite3.OperationalError.
            fts_query = _fts_query(q)
            if not fts_query:
                return {"items": [], **_paginate(0, page, per_page)}

            # Join cases_fts to cases via rowid and apply the MATCH plus all
            # other filters (field/blocker_type/min_score) together in one
            # WHERE, so total/LIMIT/OFFSET reflect the fully-filtered result
            # set rather than the raw (unfiltered) FTS match window.
            fts_where = ["cases_fts MATCH ?"] + where_clauses
            fts_params = [fts_query] + params
            fts_where_sql = "WHERE " + " AND ".join(fts_where)
            try:
                total = conn.execute(
                    f"""SELECT COUNT(*) FROM cases c
                        JOIN cases_fts ON cases_fts.rowid = c.rowid
                        {fts_where_sql}""",
                    fts_params,
                ).fetchone()[0]
                if total == 0:
                    return {"items": [], **_paginate(0, page, per_page)}
                rows = conn.execute(
                    f"""SELECT c.*,
                            (SELECT COUNT(*) FROM signals s WHERE s.case_id = c.id) AS signal_count
                        FROM cases c
                        JOIN cases_fts ON cases_fts.rowid = c.rowid
                        {fts_where_sql}
                        ORDER BY cases_fts.rank
                        LIMIT ? OFFSET ?""",
                    fts_params + [per_page, offset],
                ).fetchall()
            except sqlite3.OperationalError:
                raise HTTPException(status_code=400, detail="invalid search query")
        else:
            where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

            total = conn.execute(
                f"SELECT COUNT(*) FROM cases c {where_sql}", params
            ).fetchone()[0]

            rows = conn.execute(
                f"""SELECT c.*,
                        (SELECT COUNT(*) FROM signals s WHERE s.case_id = c.id) AS signal_count
                    FROM cases c {where_sql}
                    ORDER BY c.score DESC, c.id
                    LIMIT ? OFFSET ?""",
                params + [per_page, offset],
            ).fetchall()

        items = []
        for row in rows:
            d = _row_to_dict(row)
            # Rename DB columns back to API shape
            d["from"] = d.pop("from_field", None)
            d["then"] = d.pop("then_text", None)
            d["blockerType"] = d.pop("blocker_type", None)
            items.append(d)

        return {"items": items, **_paginate(total, page, per_page)}
    finally:
        conn.close()


@app.get("/cases/{case_id}")
def get_case(case_id: str):
    conn = _get_db()
    try:
        row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
        d = _row_to_dict(row)
        d["from"] = d.pop("from_field", None)
        d["then"] = d.pop("then_text", None)
        d["blockerType"] = d.pop("blocker_type", None)

        # Attach signals for this case
        sigs = conn.execute(
            """SELECT s.*, p.title AS paper_title, p.url AS paper_url
               FROM signals s LEFT JOIN papers p ON s.paper_id = p.id
               WHERE s.case_id = ?
               ORDER BY s.judge_score DESC NULLS LAST, s.id DESC""",
            (case_id,),
        ).fetchall()
        d["signals"] = [_reshape_signal(_row_to_dict(s)) for s in sigs]
        return d
    finally:
        conn.close()


@app.get("/signals")
def list_signals(
    page: int = Query(1, ge=1, le=10_000_000),
    per_page: int = Query(100, ge=1, le=500),
    case_id: str | None = Query(None),
    provenance: str | None = Query(None, description="pipeline | seed"),
    min_score: float | None = Query(None, description="Min judge score"),
    match_source: str | None = Query(None, description="taxonomy | semantic | both"),
):
    conn = _get_db()
    try:
        where_clauses: list[str] = []
        params: list[Any] = []

        if case_id:
            where_clauses.append("s.case_id = ?")
            params.append(case_id)
        if provenance:
            where_clauses.append("s.provenance = ?")
            params.append(provenance)
        if min_score is not None:
            where_clauses.append("s.judge_score >= ?")
            params.append(min_score)
        if match_source:
            where_clauses.append("s.match_source = ?")
            params.append(match_source)

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        total = conn.execute(
            f"SELECT COUNT(*) FROM signals s {where_sql}", params
        ).fetchone()[0]

        offset = (page - 1) * per_page
        rows = conn.execute(
            f"""SELECT s.*, c.title AS case_title, c.blocker_type,
                    p.title AS paper_title, p.url AS paper_url
                FROM signals s
                LEFT JOIN cases c ON s.case_id = c.id
                LEFT JOIN papers p ON s.paper_id = p.id
                {where_sql}
                ORDER BY s.judge_score DESC NULLS LAST, s.created_at DESC
                LIMIT ? OFFSET ?""",
            params + [per_page, offset],
        ).fetchall()

        items = [_reshape_signal(_row_to_dict(row)) for row in rows]

        return {"items": items, **_paginate(total, page, per_page)}
    finally:
        conn.close()


@app.get("/runs")
def list_runs(limit: int = Query(20, ge=1, le=100)):
    conn = _get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return {"items": [dict(r) for r in rows]}
    finally:
        conn.close()
