"""Compare computed portfolio KPIs against baseline/target and raise simple alerts.

This is the automated-reminder half of the governance-assist logic: it does not
generate new numbers, it decides which already-computed numbers deserve an
owner's attention this cycle.
"""
from __future__ import annotations

import pandas as pd


def build_alerts(kpis: dict, review_evaluated: pd.DataFrame, monitoring_policy: dict) -> pd.DataFrame:
    watch_days = monitoring_policy["portfolio_alerts"]["overdue_review_watch_days"]
    gap_warning = monitoring_policy["portfolio_alerts"]["control_gap_rate_warning_pct"]

    alerts = []
    due_soon = review_evaluated[review_evaluated.review_urgency.eq("Due within 14 days")]
    for r in due_soon.itertuples():
        alerts.append({"alert_type": "Review due soon", "use_case_id": r.use_case_id, "severity": "Info",
                        "message": f"Review due within {watch_days} days for {r.use_case_id} (risk tier {r.risk_tier_auto})."})
    overdue = review_evaluated[review_evaluated.is_overdue]
    for r in overdue.itertuples():
        severity = "Critical" if r.review_urgency == "Critically overdue" else "High"
        alerts.append({"alert_type": "Review overdue", "use_case_id": r.use_case_id, "severity": severity,
                        "message": f"{r.review_urgency} review for {r.use_case_id} (risk tier {r.risk_tier_auto})."})

    if 100 - kpis["documentation_complete_pct"] > gap_warning:
        alerts.append({"alert_type": "Portfolio control gap", "use_case_id": None, "severity": "High",
                        "message": f"Documentation completeness is {kpis['documentation_complete_pct']:.1f}%, "
                                   f"below the {100 - gap_warning:.0f}% control-gap warning floor."})
    if kpis["unmanaged_ai_systems_count"] > kpis["baseline_and_target"]["unmanaged_ai_systems_count"]["target"]:
        alerts.append({"alert_type": "Unmanaged AI systems", "use_case_id": None, "severity": "High",
                        "message": f"{kpis['unmanaged_ai_systems_count']} systems remain Shadow/Unmanaged, above the "
                                   f"target of {kpis['baseline_and_target']['unmanaged_ai_systems_count']['target']}."})
    return pd.DataFrame(alerts)


def kpi_scorecard(kpis: dict) -> pd.DataFrame:
    bt = kpis["baseline_and_target"]
    rows = [
        {"kpi": "Inventory coverage %", "baseline": bt["inventory_coverage_pct"]["baseline"], "target": bt["inventory_coverage_pct"]["target"], "current": kpis["inventory_coverage_pct"]},
        {"kpi": "Ownership assigned %", "baseline": bt["ownership_assigned_pct"]["baseline"], "target": bt["ownership_assigned_pct"]["target"], "current": kpis["ownership_assigned_pct"]},
        {"kpi": "Overdue reviews %", "baseline": bt["overdue_reviews_pct"]["baseline"], "target": bt["overdue_reviews_pct"]["target"], "current": kpis["overdue_reviews_pct"]},
        {"kpi": "Control gap rate % (missing docs)", "baseline": bt["control_gap_rate_pct"]["baseline"], "target": bt["control_gap_rate_pct"]["target"], "current": round(100 - kpis["documentation_complete_pct"], 1)},
        {"kpi": "Unmanaged AI systems (count)", "baseline": bt["unmanaged_ai_systems_count"]["baseline"], "target": bt["unmanaged_ai_systems_count"]["target"], "current": kpis["unmanaged_ai_systems_count"]},
    ]
    df = pd.DataFrame(rows)
    df["direction"] = df.apply(lambda r: "higher_is_better" if r["kpi"] in ("Inventory coverage %", "Ownership assigned %") else "lower_is_better", axis=1)
    df["on_target"] = df.apply(lambda r: r.current >= r.target if r.direction == "higher_is_better" else r.current <= r.target, axis=1)
    return df
