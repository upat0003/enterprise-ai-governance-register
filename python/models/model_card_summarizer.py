"""Templated, extractive model-card summaries for each AI system.

This is deliberately not generative: every sentence is a fixed template with
structured fields substituted in from the register itself (system attributes,
its linked use cases and their risk tiers, open incidents). Two systems with
identical attributes produce identical summaries. That determinism is the
point — it makes the output auditable and makes any drift in wording a
reviewable code change rather than a model sampling artefact.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE


def summarise(systems: pd.DataFrame, use_cases_classified: pd.DataFrame, incidents: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for s in systems.itertuples():
        linked = use_cases_classified[use_cases_classified.system_id == s.system_id]
        tier_counts = linked.risk_tier_auto.value_counts().to_dict()
        top_tier = max(tier_counts, key=lambda t: (["Low", "Medium", "High", "Critical"].index(t), tier_counts[t])) if tier_counts else "Not assessed"
        open_incidents = incidents[(incidents.system_id == s.system_id) & (incidents.incident_status != "Closed")]
        vendor_clause = f"provided by {s.vendor_id}" if pd.notna(s.vendor_id) else "built in-house"
        foundation_clause = f" It is built on the {s.foundation_model_family} foundation model family." if pd.notna(s.foundation_model_family) else ""
        summary = (
            f"{s.system_name} is a {s.system_type.lower()}, {vendor_clause}, hosted as {s.hosting.lower()}, "
            f"currently {s.status.lower()}.{foundation_clause} It supports {len(linked)} registered use case(s); "
            f"the highest risk tier among them is {top_tier}. "
            f"{len(open_incidents)} incident(s) are currently open against this system."
        )
        rows.append({
            "system_id": s.system_id, "system_name": s.system_name, "summary": summary,
            "linked_use_cases": len(linked), "highest_risk_tier": top_tier, "open_incidents": len(open_incidents),
            "requires_human_validation": HUMAN_VALIDATION_NOTICE,
        })
    return pd.DataFrame(rows)
