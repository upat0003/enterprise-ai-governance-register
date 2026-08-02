import pandas as pd

from python.features.risk_features import build_features
from python.models.risk_classifier import classify, evaluate_against_manual_review
from python.utils import governance_policy

POLICY = governance_policy()


def _use_case(**overrides):
    base = {
        "use_case_id": "UC-TEST-1", "description": "A routine internal reporting tool.",
        "decision_autonomy": "Human-in-the-loop", "stakeholder_impact": "Internal only",
        "data_sensitivity": "None or public", "deployment_scale": "Pilot (<100 users)",
        "explainability": "Fully interpretable (rules or scorecard)", "vendor_dependency": "In-house built",
        "risk_tier_manual": None,
    }
    base.update(overrides)
    return base


def test_low_risk_use_case_classifies_low():
    df = pd.DataFrame([_use_case()])
    features = build_features(df, POLICY)
    classified = classify(df, features, POLICY)
    assert classified.iloc[0].risk_tier_auto == "Low"


def test_high_impact_use_case_classifies_critical_or_high():
    df = pd.DataFrame([_use_case(
        decision_autonomy="Fully automated",
        stakeholder_impact="Vulnerable individuals or safety/legal/financial/health outcomes",
        data_sensitivity="Special category / biometric / health / minors",
        deployment_scale="External / mass-market (>10000 users)",
        explainability="Opaque / generative / foundation model",
        vendor_dependency="Embedded copilot outside org control",
    )])
    features = build_features(df, POLICY)
    classified = classify(df, features, POLICY)
    assert classified.iloc[0].risk_tier_auto == "Critical"


def test_keyword_override_forces_critical_regardless_of_score():
    df = pd.DataFrame([_use_case(description="Internal pilot exploring social scoring of employee behaviour.")])
    features = build_features(df, POLICY)
    classified = classify(df, features, POLICY)
    assert classified.iloc[0].risk_tier_auto == "Critical"
    assert "social scoring" in classified.iloc[0].override_keyword_hits


def test_evaluation_against_manual_review_computes_real_metrics():
    df = pd.DataFrame([
        _use_case(use_case_id="UC-1", risk_tier_manual="Low"),
        _use_case(use_case_id="UC-2", risk_tier_manual="Critical",
                   decision_autonomy="Fully automated", stakeholder_impact="Vulnerable individuals or safety/legal/financial/health outcomes",
                   data_sensitivity="Special category / biometric / health / minors",
                   deployment_scale="External / mass-market (>10000 users)",
                   explainability="Opaque / generative / foundation model",
                   vendor_dependency="Embedded copilot outside org control"),
    ])
    features = build_features(df, POLICY)
    classified = classify(df, features, POLICY)
    result = evaluate_against_manual_review(classified)
    assert result["n_labelled"] == 2
    assert result["accuracy"] == 1.0
