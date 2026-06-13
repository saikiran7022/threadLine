"""signals.py — canonical signal object shape for ThreadLine."""
from __future__ import annotations

from typing import Any


def taxonomy_block(
    intersection_ids: list[str],
    intersection_labels: list[str],
    capability_classes: list[str],
    case_classes: list[str],
) -> dict[str, list[str]]:
    return {
        "intersection_ids": sorted(intersection_ids),
        "intersection_labels": intersection_labels,
        "capability_classes": sorted(capability_classes),
        "case_classes": sorted(case_classes),
    }


def _labels_for_ids(tax: dict, ids: list[str]) -> list[str]:
    bc = tax.get("blocker_classes", {})
    out = []
    for i in sorted(ids):
        meta = bc.get(i)
        out.append(meta["label"] if meta else i)
    return out


def _sources_from_cap(cap: dict) -> list[dict[str, str]]:
    url = (cap.get("source_url") or "").strip()
    if not url:
        return []
    src: dict[str, str] = {"url": url}
    title = cap.get("source_title")
    if title:
        src["title"] = title
    sid = cap.get("source_id")
    if sid:
        src["arxiv_id"] = sid
    source_type = cap.get("source")
    if source_type:
        src["source_type"] = source_type
    return [src]


def migrate_tuple_signal(row: list) -> dict[str, Any]:
    date, channel, headline, case_id, delta = row
    return {
        "date": date,
        "channel": channel,
        "headline": headline,
        "caseId": case_id,
        "delta": delta,
        "sources": [],
        "provenance": "seed",
        "taxonomy": taxonomy_block([], [], [], []),
        "scores": {"extraction_confidence": None, "judge": None},
    }


def build_rationale(
    field: str,
    intersection_labels: list[str],
    case_title: str,
) -> str:
    labels = ", ".join(intersection_labels) if intersection_labels else "related capabilities"
    return (
        f"New work in {field} advances {labels} — overlapping the blocker for “{case_title}”."
    )[:200]


def build_pipeline_signal(
    *,
    date: str,
    cap: dict,
    case: dict,
    case_class_ids: list[str],
    tax: dict,
    delta: int,
    headline: str,
    judge_score: float | None,
    mechanism: str = "",
    rationale: str | None = None,
    match_source: str = "taxonomy",
) -> dict[str, Any]:
    cap_ids = list(cap.get("blocker_classes") or [])
    case_ids = list(case_class_ids)
    inter = sorted(set(cap_ids) & set(case_ids))
    inter_labels = _labels_for_ids(tax, inter)
    sources = _sources_from_cap(cap)
    provenance = "pipeline" if sources else "unknown"
    return {
        "date": date,
        "channel": "paper",
        "headline": headline,
        "caseId": case["id"],
        "delta": delta,
        "sources": sources,
        "provenance": provenance,
        "taxonomy": taxonomy_block(inter, inter_labels, cap_ids, case_ids),
        "scores": {
            "extraction_confidence": cap.get("confidence"),
            "judge": judge_score,
        },
        "rationale": rationale if rationale else build_rationale(cap.get("field", ""), inter_labels, case["title"]),
        "mechanism": mechanism or "",
        "match_source": match_source,
    }
