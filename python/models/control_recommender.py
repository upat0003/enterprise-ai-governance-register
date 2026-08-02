"""Recommend controls for a use case by looking its risk tier up against the control library.

Pure lookup logic: for a given risk tier, the control library declares which
controls are applicable (`applicable_tiers`); anything applicable that is not
already `Implemented` or `Not applicable` in `control_assessments` is
recommended, prioritised by control category and how overdue the use case's
tier makes it.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE

PRIORITY_BY_TIER = {"Critical": "Immediate", "High": "Next review cycle", "Medium": "Scheduled", "Low": "Optional"}


def recommend(classified: pd.DataFrame, control_library: pd.DataFrame, control_assessments: pd.DataFrame) -> pd.DataFrame:
    closed_statuses = {"Implemented", "Not applicable"}
    existing = control_assessments[control_assessments.assessment_status.isin(closed_statuses)][["use_case_id", "control_id"]]
    existing_pairs = set(map(tuple, existing.values))

    rows = []
    for r in classified.itertuples():
        applicable = control_library[control_library.applicable_tiers.str.contains(r.risk_tier_auto)]
        for c in applicable.itertuples():
            if (r.use_case_id, c.control_id) in existing_pairs:
                continue
            rows.append({
                "use_case_id": r.use_case_id, "control_id": c.control_id, "control_name": c.control_name,
                "category": c.category, "risk_tier": r.risk_tier_auto,
                "recommendation_priority": PRIORITY_BY_TIER[r.risk_tier_auto],
                "recommendation_reason": f"Control is applicable to {r.risk_tier_auto}-tier use cases and has no implemented or "
                                         f"not-applicable assessment on file.",
                "requires_human_validation": HUMAN_VALIDATION_NOTICE,
            })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    priority_rank = {"Immediate": 0, "Next review cycle": 1, "Scheduled": 2, "Optional": 3}
    out["_rank"] = out.recommendation_priority.map(priority_rank)
    out = out.sort_values(["_rank", "use_case_id"]).drop(columns="_rank")
    return out
