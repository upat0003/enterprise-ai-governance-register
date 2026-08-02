"""Compare each use case against the full policy requirement checklist.

Combines documentation completeness, required approval-stage sign-off and
human-oversight presence into a single per-use-case compliance score and a
portfolio compliance rate — the composite view the AI Governance Board actually
asks for, rather than any one control in isolation.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE

APPROVAL_STAGES_REQUIRED = {
    "Critical": ["Business Sponsor", "Data Protection", "Security", "AI Governance Board"],
    "High": ["Business Sponsor", "Data Protection", "Security"],
    "Medium": ["Business Sponsor", "Data Protection"],
    "Low": ["Business Sponsor"],
}


def check(classified: pd.DataFrame, doc_gaps: pd.DataFrame, approvals: pd.DataFrame, human_oversight: pd.DataFrame) -> pd.DataFrame:
    approved = approvals[approvals.decision.isin(["Approved", "Approved with conditions"])]
    approved_stage_sets = approved.groupby("use_case_id").approval_stage.apply(set).to_dict()
    oversight_map = human_oversight.set_index("use_case_id").oversight_mechanism.to_dict()
    doc_map = doc_gaps.set_index("use_case_id")[["missing_documents", "documentation_complete"]].to_dict("index")

    rows = []
    for r in classified.itertuples():
        required_stages = set(APPROVAL_STAGES_REQUIRED[r.risk_tier_auto])
        have_stages = approved_stage_sets.get(r.use_case_id, set())
        missing_stages = sorted(required_stages - have_stages)
        oversight_defined = oversight_map.get(r.use_case_id, "None documented") != "None documented"
        doc_info = doc_map.get(r.use_case_id, {"missing_documents": None, "documentation_complete": False})

        checks_passed = sum([
            doc_info["documentation_complete"] is True,
            len(missing_stages) == 0,
            oversight_defined,
        ])
        rows.append({
            "use_case_id": r.use_case_id, "risk_tier": r.risk_tier_auto,
            "documentation_complete": bool(doc_info["documentation_complete"]),
            "missing_approval_stages": "; ".join(missing_stages) if missing_stages else None,
            "human_oversight_defined": oversight_defined,
            "compliance_score_pct": round(checks_passed / 3 * 100, 1),
            "fully_compliant": checks_passed == 3,
            "requires_human_validation": HUMAN_VALIDATION_NOTICE,
        })
    return pd.DataFrame(rows)


def portfolio_summary(checked: pd.DataFrame) -> dict:
    return {
        "fully_compliant_pct": round(float(checked.fully_compliant.mean() * 100), 1),
        "by_tier_compliance_pct": checked.groupby("risk_tier").compliance_score_pct.mean().round(1).to_dict(),
        "missing_approval_stage_count": int(checked.missing_approval_stages.notna().sum()),
    }
