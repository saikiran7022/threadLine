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


def _base_args():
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
    return dict(
        date="JUN 12",
        cap=cap,
        case=case,
        case_class_ids=["interface.efficiency"],
        tax=tax,
        delta=3,
        headline="Better membranes (cross-field: Materials & Chem)",
        judge_score=0.81,
    )


def test_build_pipeline_signal_uses_judge_rationale_when_given():
    sig = build_pipeline_signal(
        **_base_args(),
        rationale="This directly addresses the membrane efficiency blocker.",
        mechanism="Improved membranes reduce fouling and raise flux.",
    )
    assert sig["rationale"] == "This directly addresses the membrane efficiency blocker."
    assert sig["mechanism"] == "Improved membranes reduce fouling and raise flux."


def test_build_pipeline_signal_falls_back_to_template_rationale():
    sig = build_pipeline_signal(**_base_args())
    assert "Osmotic Power" in sig["rationale"]
    assert sig["rationale"].startswith("New work in Materials & Chem advances")


def test_build_pipeline_signal_always_includes_mechanism_key():
    sig_with = build_pipeline_signal(**_base_args(), mechanism="Some mechanism.")
    sig_without = build_pipeline_signal(**_base_args())
    assert sig_with["mechanism"] == "Some mechanism."
    assert sig_without["mechanism"] == ""


def test_build_pipeline_signal_match_source_defaults_to_taxonomy():
    sig = build_pipeline_signal(**_base_args())
    assert sig["match_source"] == "taxonomy"


def test_build_pipeline_signal_match_source_flows_through():
    for source in ("taxonomy", "semantic", "both"):
        sig = build_pipeline_signal(**_base_args(), match_source=source)
        assert sig["match_source"] == source


def test_build_pipeline_signal_provenance_is_pipeline_even_without_source_url():
    # Regression: build_pipeline_signal is only ever called for genuine
    # pipeline-derived signals (channel="paper", from correlate.py). It must
    # not be demoted to provenance="unknown" just because the source
    # capability lacks a source_url (e.g. an ingest item missing 'url') --
    # otherwise pipeline.rejudge's backfill sweep (which filters on
    # provenance == "pipeline") permanently skips these signals, and
    # site/index.html's renderSignalTrust loses its "not judge-scored" chip
    # for them. The "no primary link" case is already independently surfaced
    # via the empty `sources` list.
    args = _base_args()
    args["cap"] = dict(args["cap"])
    args["cap"].pop("source_url", None)

    sig = build_pipeline_signal(**args)

    assert sig["provenance"] == "pipeline"
    assert sig["sources"] == []
