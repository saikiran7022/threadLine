from pipeline.signals import (
    build_pipeline_signal,
    migrate_tuple_signal,
    taxonomy_block,
)


def test_migrate_tuple_signal_seed_shape():
    row = ["JUN 09", "paper", "Headline here", "osmo", 4]
    sig = migrate_tuple_signal(row)
    assert sig["date"] == "JUN 09"
    assert sig["channel"] == "paper"
    assert sig["headline"] == "Headline here"
    assert sig["caseId"] == "osmo"
    assert sig["delta"] == 4
    assert sig["provenance"] == "seed"
    assert sig["sources"] == []
    assert sig["taxonomy"]["intersection_ids"] == []
    assert sig["scores"]["extraction_confidence"] is None
    assert sig["scores"]["judge"] is None


def test_build_pipeline_signal_full():
    tax = {
        "blocker_classes": {
            "interface.efficiency": {"label": "Membrane / interface efficiency"},
            "material.limits": {"label": "Material limits"},
        }
    }
    cap = {
        "field": "Materials & Chem",
        "capability": "Better membranes",
        "blocker_classes": ["interface.efficiency", "material.limits"],
        "confidence": 0.72,
        "source_url": "http://arxiv.org/abs/2606.10001v1",
        "source_title": "Membrane paper",
        "source_id": "2606.10001v1",
    }
    case = {"id": "osmo", "title": "Osmotic Power", "blockerType": "Membrane / interface efficiency"}
    case_ids = ["interface.efficiency"]

    sig = build_pipeline_signal(
        date="JUN 12",
        cap=cap,
        case=case,
        case_class_ids=case_ids,
        tax=tax,
        delta=3,
        headline="Better membranes (cross-field: Materials & Chem)",
        judge_score=0.81,
    )
    assert sig["provenance"] == "pipeline"
    assert sig["caseId"] == "osmo"
    assert sig["delta"] == 3
    assert sig["sources"][0]["url"] == "http://arxiv.org/abs/2606.10001v1"
    assert sig["sources"][0]["arxiv_id"] == "2606.10001v1"
    assert "interface.efficiency" in sig["taxonomy"]["intersection_ids"]
    assert "Membrane / interface efficiency" in sig["taxonomy"]["intersection_labels"]
    assert sig["scores"]["extraction_confidence"] == 0.72
    assert sig["scores"]["judge"] == 0.81
    assert "Osmotic Power" in sig["rationale"]


def test_taxonomy_block_empty_intersection():
    block = taxonomy_block([], [], [], [])
    assert block["intersection_ids"] == []
    assert block["intersection_labels"] == []
