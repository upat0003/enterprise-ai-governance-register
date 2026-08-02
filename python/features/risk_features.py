"""Translate the six governance risk factors on a use case into numeric sub-scores.

Every scale value in `configs/governance_policy.yml` is mapped to a point value.
This module only encodes the mapping and produces a tidy features frame — the
weighting, thresholding and tier assignment lives in
`python/models/risk_classifier.py` so the scoring policy and the scoring engine
can be reasoned about, tested and changed independently.
"""
from __future__ import annotations

import pandas as pd

FACTOR_COLUMNS = {
    "decision_autonomy": "decision_autonomy",
    "stakeholder_impact": "stakeholder_impact",
    "data_sensitivity": "data_sensitivity",
    "deployment_scale": "deployment_scale",
    "explainability": "explainability",
    "vendor_dependency": "vendor_dependency",
}


def build_features(use_cases: pd.DataFrame, policy: dict) -> pd.DataFrame:
    factors = policy["risk_factors"]
    out = use_cases[["use_case_id"]].copy()
    for factor_key, column in FACTOR_COLUMNS.items():
        scale = factors[factor_key]["scale"]
        out[f"{factor_key}_score"] = use_cases[column].map(scale)
        if out[f"{factor_key}_score"].isna().any():
            out[f"{factor_key}_score"] = out[f"{factor_key}_score"].fillna(0)
    out["composite_score"] = out[[f"{k}_score" for k in FACTOR_COLUMNS]].sum(axis=1)
    out["max_possible_score"] = sum(factors[k]["weight"] for k in FACTOR_COLUMNS)
    out["composite_score_pct"] = (out["composite_score"] / out["max_possible_score"] * 100).round(1)
    return out
