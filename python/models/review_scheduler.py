"""Flag overdue and upcoming AI use-case reviews against the tiered cadence policy.

A use case is overdue when `next_review_date` has passed, or when no review
date is on file at all (treated as the worst case — an unscheduled review is
not a review). Urgency buckets drive the "Review Status" dashboard page and
the automated reminder narrative in the governance summary generator.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE


def evaluate(classified: pd.DataFrame, review_schedule: pd.DataFrame, as_of: str | None = None) -> pd.DataFrame:
    as_of_ts = pd.Timestamp(as_of) if as_of else pd.Timestamp.today().normalize()
    merged = classified[["use_case_id", "risk_tier_auto"]].merge(review_schedule, on="use_case_id", how="left")
    merged["next_review_date"] = pd.to_datetime(merged["next_review_date"], errors="coerce")
    merged["last_review_date"] = pd.to_datetime(merged["last_review_date"], errors="coerce")
    merged["days_overdue"] = (as_of_ts - merged.next_review_date).dt.days
    merged["never_scheduled"] = merged.next_review_date.isna()

    def bucket(r):
        if r.never_scheduled:
            return "Unscheduled"
        if r.days_overdue > 30:
            return "Critically overdue"
        if r.days_overdue > 0:
            return "Overdue"
        if r.days_overdue > -14:
            return "Due within 14 days"
        return "On schedule"

    merged["review_urgency"] = merged.apply(bucket, axis=1)
    merged["is_overdue"] = merged.review_urgency.isin(["Overdue", "Critically overdue", "Unscheduled"])
    merged["requires_human_validation"] = HUMAN_VALIDATION_NOTICE
    return merged


def portfolio_summary(evaluated: pd.DataFrame) -> dict:
    return {
        "overdue_pct": round(float(evaluated.is_overdue.mean() * 100), 1),
        "unscheduled_count": int(evaluated.never_scheduled.sum()),
        "critically_overdue_count": int(evaluated.review_urgency.eq("Critically overdue").sum()),
        "by_tier_overdue_pct": evaluated.groupby("risk_tier_auto").is_overdue.mean().mul(100).round(1).to_dict(),
    }
