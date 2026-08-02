"""Identify missing governance documentation against the tiered requirement policy.

`configs/governance_policy.yml -> required_documentation` lists the documentation
items expected per risk tier in business language (e.g. `model_card_complete`).
Each item is backed by a specific control in the control library — this module
maps the two, checks assessment status, and reports what is missing per use
case and in aggregate.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE

DOC_TO_CONTROL = {
    "model_card_complete": "CTL-01",
    "data_card_complete": "CTL-02",
    "privacy_assessment_complete": "CTL-03",
    "dpia_complete": "CTL-03",
    "security_assessment_complete": "CTL-04",
    "fairness_assessment_complete": "CTL-05",
    "human_oversight_defined": "CTL-06",
    "vendor_risk_assessment_complete": "CTL-09",
}


def detect_gaps(classified: pd.DataFrame, control_assessments: pd.DataFrame, policy: dict) -> pd.DataFrame:
    required = policy["required_documentation"]
    implemented = set(map(tuple, control_assessments[control_assessments.assessment_status.eq("Implemented")][["use_case_id", "control_id"]].values))

    rows = []
    for r in classified.itertuples():
        required_items = required.get(r.risk_tier_auto, [])
        missing = [item for item in required_items if (r.use_case_id, DOC_TO_CONTROL[item]) not in implemented]
        rows.append({
            "use_case_id": r.use_case_id, "risk_tier": r.risk_tier_auto,
            "required_documents": len(required_items), "missing_documents": len(missing),
            "missing_document_list": "; ".join(missing) if missing else None,
            "documentation_complete": len(missing) == 0,
            "requires_human_validation": HUMAN_VALIDATION_NOTICE,
        })
    return pd.DataFrame(rows)


def portfolio_summary(gaps: pd.DataFrame) -> dict:
    return {
        "use_cases_assessed": len(gaps),
        "documentation_complete_pct": round(float(gaps.documentation_complete.mean() * 100), 1),
        "by_tier": gaps.groupby("risk_tier").documentation_complete.mean().mul(100).round(1).to_dict(),
        "total_missing_documents": int(gaps.missing_documents.sum()),
    }
