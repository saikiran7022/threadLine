"""
ingest.py — Stage 1: harvest fresh capability signals from all configured sources.

Replaces pipeline/ingest_arxiv.py with a multi-source ingest runner built on
the Source plugin interface (pipeline/sources/). Auto-discovers Source subclasses
in pipeline/sources/, reads per-source config from data/sources_config.json
(falling back to pipeline/sources_config.example.json), and writes fresh items
to data/inbox.json with cross-source dedupe via data/seen_ids.json.

Usage:
    python -m pipeline.ingest --days 7 --max 50
    python -m pipeline.ingest --dry-run        # use bundled fixtures, no network
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LEDGER = DATA / "seen_ids.json"
INBOX = DATA / "inbox.json"          # normalized, un-extracted items
FIXTURES = Path(__file__).parent / "fixtures" / "arxiv_sample.json"

SOURCES_DIR = Path(__file__).parent / "sources"


def _load_json(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def _atomic_write_json(path: Path, data) -> None:
    """Write JSON to ``path`` atomically (tempfile in the same dir + os.replace).

    os.replace is atomic on POSIX and Windows, so a crash/kill mid-write
    (OOM, kill -9, container preemption, power loss) leaves the previous
    valid file completely untouched instead of a truncated/corrupt one that
    would raise json.JSONDecodeError on the next run's read — defeating the
    documented crash-safe/resume guarantee. Mirrors embeddings.py's
    _flush_cache().
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=path.name + ".", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(data, indent=1))
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _discover_sources() -> dict[str, type]:
    """Auto-discover Source subclasses in pipeline/sources/.

    Imports every .py file in pipeline/sources/ except __init__.py and base.py,
    then collects all classes that inherit from Source.
    """
    from pipeline.sources.base import Source

    sources: dict[str, type] = {}
    for fpath in sorted(SOURCES_DIR.glob("*.py")):
        if fpath.name in ("__init__.py", "base.py"):
            continue
        mod_name = f"pipeline.sources.{fpath.stem}"
        mod = importlib.import_module(mod_name)
        for attr_name in dir(mod):
            attr = getattr(mod, attr_name)
            if (
                isinstance(attr, type)
                and issubclass(attr, Source)
                and attr is not Source
            ):
                sources[attr.name] = attr
    return sources


def _migrate_bare_ids(seen: set[str]) -> None:
    """Migrate bare arxiv IDs in seen_ids.json to 'arxiv:' prefixed format.

    On first migration run, existing bare IDs (e.g. '2301.12345' or
    '2301.12345v1') are converted to 'arxiv:2301.12345'. Already-prefixed
    entries are left unchanged.
    """
    updated = False
    new_seen: set[str] = set()
    for sid in seen:
        # Already has a source prefix — keep as-is
        if ":" in sid:
            new_seen.add(sid)
            continue
        # Looks like an arXiv ID (digits, dots, maybe a 'v' suffix)
        if sid and sid[0].isdigit():
            # Strip version suffix for the canonical ID
            canonical = sid.split("v")[0] if "v" in sid else sid
            new_seen.add(f"arxiv:{canonical}")
            updated = True
        else:
            new_seen.add(sid)
    if updated:
        seen.clear()
        seen.update(new_seen)
        _atomic_write_json(LEDGER, sorted(seen))
        print("[ingest] migrated bare arxiv IDs to 'arxiv:' prefix in seen_ids.json")


def _load_config(config_path: str | None = None) -> dict:
    """Load source config from the given path, data/sources_config.json, or
    the example config in pipeline/sources_config.example.json."""
    if config_path:
        return json.loads(Path(config_path).read_text())
    real = DATA / "sources_config.json"
    example = ROOT / "pipeline" / "sources_config.example.json"
    if real.exists():
        return json.loads(real.read_text())
    return json.loads(example.read_text())


def run(days: int, max_per_cat: int, dry_run: bool,
        sources_filter: list[str] | None = None,
        config_path: str | None = None) -> list[dict]:
    sources = _discover_sources()
    config = _load_config(config_path)
    seen: set[str] = set(_load_json(LEDGER, []))
    inbox: list[dict] = _load_json(INBOX, [])
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    # Migrate bare arxiv IDs to prefixed format on first run
    _migrate_bare_ids(seen)

    if dry_run:
        candidates = json.loads(FIXTURES.read_text())
        print(f"[ingest] dry-run: loaded {len(candidates)} fixture items")
    else:
        candidates = []
        for source_name, source_cfg in config.get("sources", {}).items():
            if sources_filter and source_name not in sources_filter:
                print(f"[ingest] skip '{source_name}': not in --source filter")
                continue
            if not source_cfg.get("enabled", False):
                print(f"[ingest] skip '{source_name}': disabled in config")
                continue
            if source_name not in sources:
                print(f"[ingest] WARN: source '{source_name}' has no plugin, skipping")
                continue
            source_cls = sources[source_name]
            instance = source_cls()
            print(f"[ingest] fetching from '{source_name}' ({source_cls.label}) ...")
            # CLI-level --days/--max are defaults a source's own JSON config
            # can still override; only fill gaps the config doesn't specify.
            effective_cfg = {"days": days, "max_per_cat": max_per_cat, **source_cfg}
            try:
                batch = instance.fetch(effective_cfg)
                print(f"[ingest] '{source_name}': {len(batch)} items returned")
                candidates.extend(batch)
            except Exception as e:
                print(f"[ingest] WARN '{source_name}': fetch failed: {e}")

    fresh = []
    for it in candidates:
        source_prefix = f"{it.get('source', 'unknown')}:"
        if not it.get("id"):
            print(f"[ingest] WARN item from '{it.get('source', 'unknown')}' missing 'id', skipping: {it}")
            continue
        prefixed_id = source_prefix + it["id"]
        if prefixed_id in seen:
            continue
        try:
            pub = datetime.fromisoformat(it["published"].replace("Z", "+00:00"))
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            if pub < cutoff:
                continue
        except (ValueError, KeyError, TypeError, AttributeError):
            pass  # keep items with unparsable dates; extractor can judge
        seen.add(prefixed_id)
        item = dict(it)
        item["id"] = prefixed_id
        fresh.append(item)

    inbox.extend(fresh)
    DATA.mkdir(exist_ok=True)
    _atomic_write_json(LEDGER, sorted(seen))
    _atomic_write_json(INBOX, inbox)
    print(f"[ingest] {len(fresh)} new items -> inbox ({len(inbox)} pending extraction)")

    # Sync new papers to SQLite (non-fatal)
    if fresh:
        try:
            from .db import conn_ctx, init_db, upsert_paper
            init_db()
            with conn_ctx() as conn:
                for item in fresh:
                    upsert_paper(conn, item)
            print(f"[ingest] synced {len(fresh)} papers → SQLite")
        except Exception as _e:
            print(f"[ingest] WARN SQLite sync failed (non-fatal): {_e}")

    return fresh


def list_sources(config_path: str | None = None) -> None:
    """Print all discovered sources with their enabled/disabled status."""
    sources = _discover_sources()
    config = _load_config(config_path)
    src_configs = config.get("sources", {})
    print("Discovered sources:")
    for name, cls in sorted(sources.items()):
        cfg = src_configs.get(name, {})
        enabled = cfg.get("enabled", False)
        status = "enabled" if enabled else "disabled"
        print(f"  {name:25s} ({cls.label:20s})  [{status}]")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--max", type=int, default=25, help="max results per category (applied as max_per_cat to sources)")
    p.add_argument("--dry-run", action="store_true", help="use bundled fixtures, no network")
    p.add_argument("--list-sources", action="store_true", help="list discovered sources and exit")
    p.add_argument("--source", type=str, default=None, metavar="SRC,...",
                   help="comma-separated source names to ingest")
    p.add_argument("--sources-config", type=str, default=None, metavar="PATH",
                   help="path to custom sources config JSON")
    a = p.parse_args()
    if a.list_sources:
        list_sources(config_path=a.sources_config)
    else:
        sources_filter = None
        if a.source:
            sources_filter = [s.strip() for s in a.source.split(",") if s.strip()]
        run(a.days, a.max, a.dry_run,
            sources_filter=sources_filter, config_path=a.sources_config)
