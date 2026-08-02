"""Keyword/rule-based risk-signal extraction from free-text use-case descriptions.

Not NLP in any statistical sense — a curated keyword-to-risk-signal dictionary
scanned with simple case-insensitive substring matching. It exists to catch
descriptive language analysts should follow up on (biometric processing,
minors, surveillance-adjacent framing) even when the structured risk factors
on the record understate it, and to demonstrate why keyword extraction is a
triage aid rather than a substitute for analyst judgement — synonyms, negation
and context are all invisible to it.
"""
from __future__ import annotations

import pandas as pd

from python.models import HUMAN_VALIDATION_NOTICE

RISK_SIGNAL_KEYWORDS = {
    "biometric": "Biometric processing signal",
    "social scoring": "Social scoring / prohibited-pattern signal",
    "covert manipulation": "Manipulative design signal",
    "surveillance": "Surveillance-adjacent signal",
    "minors": "Minors data signal",
    "health": "Health data sensitivity signal",
    "credit": "Financial decision signal",
    "loan": "Financial decision signal",
    "employment": "Employment decision signal",
    "resume": "Employment decision signal",
    "interview": "Employment decision signal",
    "fraud": "Fraud/security signal",
    "chatbot": "Conversational AI exposure signal",
    "generative": "Generative content signal",
    "summari": "Generative summarisation signal",
    "unreviewed": "Unmanaged/shadow deployment signal",
    "browser-extension": "Unmanaged/shadow deployment signal",
    "identity verification": "Identity and biometric signal",
    "sanctions": "Regulatory screening signal",
    "collections": "Vulnerable-customer signal",
    "hardship": "Vulnerable-customer signal",
}


def extract(use_cases: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in use_cases.itertuples():
        text = str(r.description).lower()
        hits = sorted({label for kw, label in RISK_SIGNAL_KEYWORDS.items() if kw in text})
        rows.append({
            "use_case_id": r.use_case_id, "risk_signals_detected": len(hits),
            "risk_signal_list": "; ".join(hits) if hits else None,
            "requires_human_validation": HUMAN_VALIDATION_NOTICE,
        })
    return pd.DataFrame(rows)
