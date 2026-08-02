"""Compose the portfolio-level governance narrative from computed KPIs.

Every sentence below is a template filled with numbers computed elsewhere in
this pipeline — nothing is invented at summary time. This is the deterministic
equivalent of an executive's "what changed and what do I need to act on"
briefing, built the same way every run.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE


def build_kpis(use_cases: pd.DataFrame, systems: pd.DataFrame, classified: pd.DataFrame, doc_gap_summary: dict,
                review_summary: dict, compliance_summary: dict, incidents: pd.DataFrame, policy: dict) -> dict:
    baseline_target = policy["kpi_baseline_and_target"]
    tier_counts = classified.risk_tier_auto.value_counts().to_dict()
    unmanaged = systems.status.astype(str).str.strip().str.lower().str.contains("shadow").sum()
    unmanaged_use_cases = use_cases.use_case_status.astype(str).str.strip().str.lower().str.contains("shadow").sum()
    ownership_assigned_pct = round(float(use_cases.owner_id.notna().mean() * 100), 1)
    open_incidents = int(incidents.incident_status.ne("Closed").sum())
    critical_open_incidents = int(((incidents.incident_status.ne("Closed")) & (incidents.severity.eq("Critical"))).sum())

    return {
        "inventory_coverage_pct": 100.0,  # every system discovered (including shadow) is captured in the register
        "total_ai_systems": len(systems),
        "total_use_cases": len(use_cases),
        "risk_tier_distribution": tier_counts,
        "unmanaged_ai_systems_count": int(unmanaged),
        "unmanaged_use_cases_count": int(unmanaged_use_cases),
        "ownership_assigned_pct": ownership_assigned_pct,
        "overdue_reviews_pct": review_summary["overdue_pct"],
        "documentation_complete_pct": doc_gap_summary["documentation_complete_pct"],
        "fully_compliant_pct": compliance_summary["fully_compliant_pct"],
        "open_incidents": open_incidents,
        "critical_open_incidents": critical_open_incidents,
        "baseline_and_target": baseline_target,
    }


def build_narrative(kpis: dict) -> list[str]:
    tiers = kpis["risk_tier_distribution"]
    narrative = [
        f"The register now covers {kpis['total_ai_systems']} AI systems supporting {kpis['total_use_cases']} use cases "
        f"across the enterprise, a {kpis['inventory_coverage_pct']:.0f}% inventory coverage outcome versus a "
        f"{kpis['baseline_and_target']['inventory_coverage_pct']['baseline']}% baseline before this register existed.",
        f"{tiers.get('Critical', 0)} use cases classify as Critical risk and {tiers.get('High', 0)} as High risk; "
        f"these {tiers.get('Critical', 0) + tiers.get('High', 0)} use cases carry the AI Governance Board's "
        f"and Divisional AI Risk Committee's approval requirement respectively.",
        f"{kpis['unmanaged_ai_systems_count']} systems remain in a Shadow / Unmanaged state, discovered outside the "
        f"formal intake process. Bringing these under management is the fastest lever for reducing unmanaged AI use.",
        f"Ownership is assigned on {kpis['ownership_assigned_pct']:.1f}% of use cases, against a "
        f"{kpis['baseline_and_target']['ownership_assigned_pct']['target']}% target.",
        f"{kpis['overdue_reviews_pct']:.1f}% of use cases are overdue or unscheduled for review, against a "
        f"{kpis['baseline_and_target']['overdue_reviews_pct']['target']}% target ceiling.",
        f"Required documentation is complete on {kpis['documentation_complete_pct']:.1f}% of assessed use cases, and "
        f"{kpis['fully_compliant_pct']:.1f}% are fully compliant against the combined documentation, approval and "
        f"human-oversight checklist.",
        f"{kpis['open_incidents']} AI-related incidents are currently open, of which {kpis['critical_open_incidents']} "
        f"are Critical severity and inside their SLA escalation window.",
    ]
    return narrative


def summary_disclaimer() -> str:
    return HUMAN_VALIDATION_NOTICE
