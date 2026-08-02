"""Deterministic AI use-case risk classifier.

Assigns a Low / Medium / High / Critical tier from the weighted composite score
in `python/features/risk_features.py`, with a keyword override for description
text that matches an unacceptable-risk pattern (see `override_keywords` in
`configs/governance_policy.yml`). Where a use case already carries a prior
human-reviewed tier (`risk_tier_manual`, populated for roughly 40% of the
portfolio from legacy ad hoc assessments), this module also scores the
automated classifier against that reviewed sample — a real, computed agreement
rate and confusion matrix, not an illustrative number.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE

TIER_ORDER = ["Low", "Medium", "High", "Critical"]


def _tier_from_score(score_pct: float, thresholds: list[dict]) -> str:
    for t in sorted(thresholds, key=lambda x: -x["min_score"]):
        if score_pct >= t["min_score"]:
            return t["tier"]
    return thresholds[-1]["tier"]


def classify(use_cases: pd.DataFrame, features: pd.DataFrame, policy: dict) -> pd.DataFrame:
    merged = use_cases.merge(features, on="use_case_id", how="left")
    thresholds = policy["risk_tiers"]
    keywords = [k.lower() for k in policy["override_keywords"]]

    def row_tier(r):
        matched = [k for k in keywords if k in str(r.description).lower()]
        if matched:
            return "Critical", matched
        return _tier_from_score(r.composite_score_pct, thresholds), []

    tiers, hits = zip(*merged.apply(row_tier, axis=1))
    merged["risk_tier_auto"] = tiers
    merged["override_keyword_hits"] = ["; ".join(h) if h else None for h in hits]
    merged["requires_human_validation"] = HUMAN_VALIDATION_NOTICE
    return merged


def evaluate_against_manual_review(classified: pd.DataFrame) -> dict:
    """Agreement of the automated tier against the pre-existing human-reviewed sample."""
    labelled = classified[classified.risk_tier_manual.notna()].copy()
    if labelled.empty:
        return {"n_labelled": 0, "accuracy": None, "confusion_matrix": {}, "per_tier": {}}
    labelled["match"] = labelled.risk_tier_auto.eq(labelled.risk_tier_manual)
    accuracy = float(labelled.match.mean())
    confusion = pd.crosstab(labelled.risk_tier_manual, labelled.risk_tier_auto).reindex(index=TIER_ORDER, columns=TIER_ORDER, fill_value=0)
    per_tier = {}
    for tier in TIER_ORDER:
        actual_pos = labelled.risk_tier_manual.eq(tier)
        pred_pos = labelled.risk_tier_auto.eq(tier)
        tp = int((actual_pos & pred_pos).sum())
        fp = int((~actual_pos & pred_pos).sum())
        fn = int((actual_pos & ~pred_pos).sum())
        precision = tp / (tp + fp) if (tp + fp) else None
        recall = tp / (tp + fn) if (tp + fn) else None
        per_tier[tier] = {"support": int(actual_pos.sum()), "precision": round(precision, 3) if precision is not None else None,
                           "recall": round(recall, 3) if recall is not None else None}
    # a classifier that is "off by one tier" (e.g. High vs Critical) is a materially
    # different failure mode from Low vs Critical — report both for honest evaluation
    tier_index = {t: i for i, t in enumerate(TIER_ORDER)}
    labelled["tier_distance"] = (labelled.risk_tier_manual.map(tier_index) - labelled.risk_tier_auto.map(tier_index)).abs()
    within_one_tier = float((labelled.tier_distance <= 1).mean())
    return {
        "n_labelled": len(labelled), "accuracy": round(accuracy, 3), "within_one_tier_rate": round(within_one_tier, 3),
        "confusion_matrix": confusion.to_dict(), "per_tier": per_tier,
    }
