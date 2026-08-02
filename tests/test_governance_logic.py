import pandas as pd

from python.models.control_recommender import recommend
from python.models.documentation_gap_detector import DOC_TO_CONTROL, detect_gaps
from python.models.review_scheduler import evaluate
from python.utils import governance_policy

POLICY = governance_policy()


def test_doc_to_control_mapping_covers_every_required_item():
    for tier, items in POLICY["required_documentation"].items():
        for item in items:
            assert item in DOC_TO_CONTROL, f"{item} for tier {tier} has no control mapping"


def test_documentation_gap_detector_flags_missing_controls():
    classified = pd.DataFrame([{"use_case_id": "UC-1", "risk_tier_auto": "Low"}])
    assessments = pd.DataFrame(columns=["use_case_id", "control_id", "assessment_status"])
    gaps = detect_gaps(classified, assessments, POLICY)
    assert gaps.iloc[0].documentation_complete == False
    assert gaps.iloc[0].missing_documents == 1


def test_documentation_gap_detector_passes_when_implemented():
    classified = pd.DataFrame([{"use_case_id": "UC-1", "risk_tier_auto": "Low"}])
    assessments = pd.DataFrame([{"use_case_id": "UC-1", "control_id": "CTL-01", "assessment_status": "Implemented"}])
    gaps = detect_gaps(classified, assessments, POLICY)
    assert gaps.iloc[0].documentation_complete == True


def test_review_scheduler_flags_overdue_and_unscheduled():
    classified = pd.DataFrame([
        {"use_case_id": "UC-1", "risk_tier_auto": "High"},
        {"use_case_id": "UC-2", "risk_tier_auto": "High"},
    ])
    schedule = pd.DataFrame([
        {"use_case_id": "UC-1", "next_review_date": "2020-01-01", "last_review_date": "2019-07-01", "review_type": "Scheduled", "reviewer_id": "OWN-0001"},
        {"use_case_id": "UC-2", "next_review_date": None, "last_review_date": None, "review_type": "Scheduled", "reviewer_id": None},
    ])
    evaluated = evaluate(classified, schedule, as_of="2026-01-01")
    assert evaluated.set_index("use_case_id").loc["UC-1", "is_overdue"]
    assert evaluated.set_index("use_case_id").loc["UC-2", "never_scheduled"]


def test_control_recommender_skips_already_implemented_controls():
    classified = pd.DataFrame([{"use_case_id": "UC-1", "risk_tier_auto": "Low"}])
    control_library = pd.DataFrame([
        {"control_id": "CTL-01", "control_name": "Model card", "category": "Model Risk", "description": "x", "applicable_tiers": "Low;Medium;High;Critical"},
    ])
    assessments = pd.DataFrame([{"use_case_id": "UC-1", "control_id": "CTL-01", "assessment_status": "Implemented"}])
    recs = recommend(classified, control_library, assessments)
    assert recs.empty
