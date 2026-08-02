"""Generate a linked, non-identifying enterprise AI use-case register.

The organisation simulated here runs predictive models, generative AI, copilots,
chatbots, vendor AI products and automated decision systems across ten business
units, with no central governance capability until now. The generator produces
realistic business patterns (risk concentrated in customer-facing automated
decisions, vendor black-box products under-assessed, shadow AI with no owner)
alongside deliberate data-quality defects (missing owners, inconsistent status
casing, orphan foreign keys, incidents closed without a close date) so the
silver-layer conformance and data-quality rules in this repository have real
defects to catch. Nothing here represents an actual organisation, vendor or
person.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED_DEFAULT = 42

BUSINESS_UNITS = [
    ("BU-01", "Retail Banking", "Consumer", "Chief Retail Officer", "National"),
    ("BU-02", "Business Banking", "Consumer", "Chief Business Banking Officer", "National"),
    ("BU-03", "Wealth Management", "Consumer", "Chief Investment Officer", "National"),
    ("BU-04", "Insurance", "Consumer", "Chief Insurance Officer", "National"),
    ("BU-05", "Human Resources", "Enterprise Services", "Chief People Officer", "National"),
    ("BU-06", "Customer Operations & Contact Centre", "Enterprise Services", "Chief Operating Officer", "National"),
    ("BU-07", "Marketing", "Enterprise Services", "Chief Marketing Officer", "National"),
    ("BU-08", "Risk & Compliance", "Control Functions", "Chief Risk Officer", "National"),
    ("BU-09", "Technology & Engineering", "Enterprise Services", "Chief Technology Officer", "National"),
    ("BU-10", "Legal & Corporate Affairs", "Control Functions", "General Counsel", "National"),
]

VENDORS = [
    ("VEN-01", "Northbridge Cloud", "Cloud Hyperscaler", "United States", True, True, True),
    ("VEN-02", "Aurora Foundation Models", "AI Platform", "United States", True, True, True),
    ("VEN-03", "Sentinel Fraud Analytics", "Point Solution", "Australia", False, True, True),
    ("VEN-04", "Meridian HR Systems", "Point Solution", "United States", True, True, False),
    ("VEN-05", "Vantage Consulting Group", "Consulting / System Integrator", "Australia", False, True, False),
    ("VEN-06", "Clearwave CX", "Point Solution", "Singapore", False, False, False),
    ("VEN-07", "Helios Cloud", "Cloud Hyperscaler", "United States", True, True, True),
    ("VEN-08", "Pinnacle Underwriting Analytics", "Point Solution", "United Kingdom", False, True, True),
    ("VEN-09", "Lumen Copilot Suite", "AI Platform", "United States", True, True, True),
    ("VEN-10", "Ironclad Security Analytics", "Point Solution", "Australia", False, True, True),
    ("VEN-11", "Vertex Marketing AI", "Point Solution", "United States", False, False, False),
    ("VEN-12", "Beacon Legal Tech", "Point Solution", "Australia", False, True, False),
    ("VEN-13", "Orbit RPA Solutions", "Point Solution", "India", False, True, False),
    ("VEN-14", "Insight Talent Analytics", "Point Solution", "Australia", False, False, False),
]

# (system_name, system_type, vendor_id or None, business_unit_id, hosting, foundation_model_family, status)
AI_SYSTEMS = [
    ("Credit Line Adjustment Predictor", "Predictive model", None, "BU-01", "Private cloud", None, "Active"),
    ("Personal Loan Approval Model", "Automated decision system", None, "BU-01", "Private cloud", None, "Active"),
    ("Mortgage Serviceability Scorer", "Predictive model", None, "BU-01", "Private cloud", None, "Active"),
    ("Retail Collections Prioritisation Engine", "Predictive model", None, "BU-01", "Private cloud", None, "Active"),
    ("Retail Contact Centre Virtual Assistant", "Chatbot", "VEN-06", "BU-06", "Vendor SaaS", "Aurora-Converse-3", "Active"),
    ("Business Lending Risk Scorer", "Predictive model", None, "BU-02", "Private cloud", None, "Active"),
    ("SME Cash-Flow Forecasting Assistant", "Generative AI", "VEN-02", "BU-02", "Vendor SaaS", "Aurora-Forecast-2", "Active"),
    ("Business Banking Relationship Copilot", "Copilot / Assistant", "VEN-09", "BU-02", "Vendor SaaS", "Lumen-Copilot-4", "Active"),
    ("Portfolio Rebalancing Recommender", "Predictive model", None, "BU-03", "Private cloud", None, "Active"),
    ("Wealth Advice Suitability Assistant", "Generative AI", "VEN-02", "BU-03", "Vendor SaaS", "Aurora-Advise-2", "Piloting"),
    ("Client Meeting Summariser", "Generative AI", "VEN-09", "BU-03", "Vendor SaaS", "Lumen-Summarise-3", "Active"),
    ("Claims Triage Model", "Automated decision system", "VEN-08", "BU-04", "Vendor SaaS", None, "Active"),
    ("Underwriting Risk Scorer", "Predictive model", "VEN-08", "BU-04", "Vendor SaaS", None, "Active"),
    ("Insurance Fraud Detection Model", "Predictive model", "VEN-03", "BU-04", "Vendor SaaS", None, "Active"),
    ("Claims Chatbot", "Chatbot", "VEN-06", "BU-04", "Vendor SaaS", "Clearwave-Bot-2", "Active"),
    ("Resume Screening Classifier", "Automated decision system", "VEN-14", "BU-05", "Vendor SaaS", None, "Active"),
    ("Candidate Interview Summariser", "Generative AI", "VEN-04", "BU-05", "Vendor SaaS", "Meridian-Summary-1", "Active"),
    ("Employee Attrition Predictor", "Predictive model", None, "BU-05", "Private cloud", None, "Active"),
    ("HR Policy Q&A Assistant", "Chatbot", "VEN-04", "BU-05", "Vendor SaaS", "Meridian-QA-1", "Active"),
    ("Workforce Sentiment & Engagement Scorer", "Predictive model", "VEN-14", "BU-05", "Vendor SaaS", None, "Piloting"),
    ("Customer Sentiment Analyser", "Predictive model", None, "BU-06", "Private cloud", None, "Active"),
    ("Contact Centre Call Summariser", "Generative AI", "VEN-09", "BU-06", "Vendor SaaS", "Lumen-Summarise-3", "Active"),
    ("Complaints Triage Classifier", "Automated decision system", None, "BU-06", "Private cloud", None, "Active"),
    ("Customer Refund Approval Bot", "Automated decision system", None, "BU-06", "Private cloud", None, "Active"),
    ("Next-Best-Action Recommender", "Predictive model", None, "BU-06", "Private cloud", None, "Active"),
    ("Marketing Content Generator", "Generative AI", "VEN-11", "BU-07", "Vendor SaaS", "Vertex-Gen-2", "Active"),
    ("Campaign Audience Segmentation Model", "Predictive model", "VEN-11", "BU-07", "Vendor SaaS", None, "Active"),
    ("Marketing Email Personalisation Engine", "Automated decision system", "VEN-11", "BU-07", "Vendor SaaS", None, "Active"),
    ("Social Listening Sentiment Model", "Predictive model", "VEN-11", "BU-07", "Vendor SaaS", None, "Retired"),
    ("AML Transaction Monitoring Model", "Predictive model", None, "BU-08", "Private cloud", None, "Active"),
    ("KYC Document Classifier", "Automated decision system", "VEN-10", "BU-08", "Vendor SaaS", None, "Active"),
    ("Regulatory Horizon-Scanning Assistant", "Generative AI", "VEN-09", "BU-08", "Vendor SaaS", "Lumen-Research-2", "Active"),
    ("Fraud Alert Triage Engine", "Automated decision system", "VEN-03", "BU-08", "Vendor SaaS", None, "Active"),
    ("Sanctions Screening Model", "Predictive model", None, "BU-08", "Private cloud", None, "Active"),
    ("Code Generation Assistant", "Copilot / Assistant", "VEN-09", "BU-09", "Vendor SaaS", "Lumen-Code-3", "Active"),
    ("IT Incident Triage Classifier", "Automated decision system", None, "BU-09", "Private cloud", None, "Active"),
    ("RPA Invoice Processing Bot", "RPA + AI", "VEN-13", "BU-09", "Vendor SaaS", None, "Active"),
    ("Access Anomaly Detection Model", "Predictive model", "VEN-10", "BU-09", "Vendor SaaS", None, "Active"),
    ("Enterprise Writing Assistant", "Copilot / Assistant", "VEN-09", "BU-09", "Vendor SaaS", "Lumen-Copilot-4", "Active"),
    ("Contract Clause Extraction Assistant", "Generative AI", "VEN-12", "BU-10", "Vendor SaaS", "Beacon-Extract-1", "Active"),
    ("Legal Research Assistant", "Generative AI", "VEN-12", "BU-10", "Vendor SaaS", "Beacon-Research-1", "Piloting"),
    ("Contract Risk Scoring Model", "Predictive model", "VEN-12", "BU-10", "Vendor SaaS", None, "Active"),
    ("Vendor Due-Diligence Screening Bot", "Automated decision system", None, "BU-10", "Private cloud", None, "Active"),
    ("Executive Briefing Summariser", "Generative AI", "VEN-09", "BU-09", "Vendor SaaS", "Lumen-Summarise-3", "Shadow / Unmanaged"),
    ("Team Productivity Analytics Dashboard AI", "Predictive model", "VEN-14", "BU-05", "Vendor SaaS", None, "Shadow / Unmanaged"),
    ("Marketing Image Generator", "Generative AI", "VEN-11", "BU-07", "Vendor SaaS", "Vertex-Image-1", "Shadow / Unmanaged"),
    ("Personal Productivity Chatbot (browser extension)", "Chatbot", None, "BU-06", "Vendor SaaS", "Unknown", "Shadow / Unmanaged"),
    ("Ad-hoc Spreadsheet Forecasting Macro-AI", "Predictive model", None, "BU-02", "Desktop", None, "Shadow / Unmanaged"),
    ("Contact Centre Quality Scoring Model", "Predictive model", "VEN-06", "BU-06", "Vendor SaaS", None, "Active"),
    ("Wealth Client Churn Predictor", "Predictive model", None, "BU-03", "Private cloud", None, "Active"),
    ("Insurance Pricing Optimisation Model", "Predictive model", "VEN-08", "BU-04", "Vendor SaaS", None, "Active"),
    ("Retail Card Fraud Scoring Model", "Predictive model", "VEN-03", "BU-01", "Vendor SaaS", None, "Active"),
    ("Onboarding Identity Verification Model", "Automated decision system", "VEN-10", "BU-01", "Vendor SaaS", None, "Active"),
    ("Employee Exit Interview Summariser", "Generative AI", "VEN-04", "BU-05", "Vendor SaaS", "Meridian-Summary-1", "Active"),
    ("Compliance Breach Classifier", "Automated decision system", None, "BU-08", "Private cloud", None, "Piloting"),
]

DECISION_TEMPLATES = {
    "BU-01": [("Credit line increase or decrease", "Consumers", "Financial"), ("Loan approval or decline", "Consumers", "Financial"),
              ("Mortgage serviceability assessment", "Consumers", "Financial"), ("Collections contact prioritisation", "Consumers", "Financial"),
              ("Card fraud hold decision", "Consumers", "Financial"), ("Identity verification pass/fail", "Consumers", "Legal")],
    "BU-02": [("Business lending risk pricing", "Consumers", "Financial"), ("Cash-flow forecast advisory", "Consumers", "Financial"),
              ("Relationship manager next action", "Consumers", "Operational")],
    "BU-03": [("Portfolio rebalancing recommendation", "Consumers", "Financial"), ("Advice suitability drafting", "Consumers", "Financial"),
              ("Client meeting note generation", "Consumers", "Operational"), ("Client churn risk flag", "Consumers", "Operational")],
    "BU-04": [("Claims triage and routing", "Consumers", "Financial"), ("Underwriting risk pricing", "Consumers", "Financial"),
              ("Fraud referral decision", "Consumers", "Legal"), ("Customer claims chat support", "Consumers", "Operational"),
              ("Premium pricing optimisation", "Consumers", "Financial")],
    "BU-05": [("Resume shortlisting decision", "Job Applicants", "Employment"), ("Interview note summarisation", "Job Applicants", "Employment"),
              ("Attrition risk flag to manager", "Employees", "Employment"), ("HR policy question answering", "Employees", "Operational"),
              ("Engagement score to manager dashboard", "Employees", "Employment"), ("Exit interview summarisation", "Employees", "Employment")],
    "BU-06": [("Sentiment-based case escalation", "Customers", "Reputational"), ("Call summarisation for case notes", "Customers", "Operational"),
              ("Complaint severity classification", "Customers", "Legal"), ("Refund approval decision", "Customers", "Financial"),
              ("Next-best-action offer", "Customers", "Operational"), ("Quality assurance scoring of agent calls", "Employees", "Employment")],
    "BU-07": [("Marketing copy generation", "General Public", "Reputational"), ("Audience segment targeting", "Customers", "Operational"),
              ("Email content personalisation", "Customers", "Operational"), ("Social sentiment tracking", "General Public", "Reputational"),
              ("Marketing image generation", "General Public", "Reputational")],
    "BU-08": [("Suspicious transaction escalation", "General Public", "Legal"), ("KYC document classification", "Customers", "Legal"),
              ("Regulatory change briefing", "Employees", "Operational"), ("Fraud alert prioritisation", "Customers", "Financial"),
              ("Sanctions match escalation", "General Public", "Legal"), ("Compliance breach classification", "Employees", "Legal")],
    "BU-09": [("Code suggestion and generation", "Employees", "Operational"), ("IT incident routing", "Employees", "Operational"),
              ("Invoice data extraction and posting", "Vendors/Suppliers", "Financial"), ("Access anomaly escalation", "Employees", "Legal"),
              ("Enterprise document drafting", "Employees", "Operational"), ("Executive briefing generation", "Employees", "Operational"),
              ("Team productivity scoring", "Employees", "Employment")],
    "BU-10": [("Contract clause extraction", "Vendors/Suppliers", "Legal"), ("Legal research drafting", "Employees", "Legal"),
              ("Contract risk scoring", "Vendors/Suppliers", "Legal"), ("Vendor due-diligence screening", "Vendors/Suppliers", "Legal")],
}

DATASET_CATALOGUE = [
    ("Customer application data", "Confidential", True, False, "Origination platform"),
    ("Bureau and credit attributes", "Restricted", True, False, "External bureau feed"),
    ("Transaction history", "Confidential", True, False, "Core banking"),
    ("Collections and hardship records", "Restricted", True, True, "Collections platform"),
    ("Card authorisation stream", "Confidential", True, False, "Card processor"),
    ("Business financial statements", "Confidential", True, False, "Lending platform"),
    ("Wealth portfolio holdings", "Confidential", True, False, "Wealth platform"),
    ("Advice meeting transcripts", "Restricted", True, False, "Meeting recording tool"),
    ("Insurance claims records", "Confidential", True, True, "Claims platform"),
    ("Underwriting risk factors", "Confidential", True, True, "Underwriting platform"),
    ("Customer identity documents", "Restricted", True, False, "Onboarding platform"),
    ("Resume and application data", "Confidential", True, False, "Applicant tracking system"),
    ("Employee HR records", "Restricted", True, False, "HR information system"),
    ("Interview recordings and transcripts", "Restricted", True, False, "Interview platform"),
    ("Employee engagement survey data", "Confidential", True, False, "Survey platform"),
    ("Contact centre call recordings", "Restricted", True, False, "Telephony platform"),
    ("Customer complaint records", "Confidential", True, False, "Case management system"),
    ("Customer contact history", "Confidential", True, False, "CRM"),
    ("Marketing customer segments", "Internal", True, False, "Marketing platform"),
    ("Campaign performance data", "Internal", False, False, "Marketing platform"),
    ("Social media public posts", "Public", False, False, "Social listening tool"),
    ("AML transaction monitoring alerts", "Restricted", True, False, "AML platform"),
    ("Sanctions watch-lists", "Confidential", False, False, "Screening platform"),
    ("Regulatory publications", "Public", False, False, "External feed"),
    ("Source code repositories", "Internal", False, False, "Version control"),
    ("IT service desk tickets", "Internal", True, False, "ITSM platform"),
    ("Supplier invoices", "Internal", False, False, "Procurement platform"),
    ("Identity and access logs", "Confidential", True, False, "Identity platform"),
    ("Internal knowledge base", "Internal", False, False, "Intranet"),
    ("Executive briefing documents", "Confidential", False, False, "Document management"),
    ("Vendor contracts", "Confidential", False, False, "Contract management system"),
    ("Legal research corpus", "Internal", False, False, "Legal research tool"),
    ("Supplier due-diligence records", "Confidential", False, False, "Procurement platform"),
    ("Employee productivity telemetry", "Restricted", True, False, "Workplace analytics tool"),
]

FIRST_NAMES = ["Olivia", "Liam", "Ava", "Noah", "Charlotte", "Ethan", "Mia", "Lucas", "Amelia", "Jack", "Isla", "Oliver",
               "Grace", "William", "Chloe", "Henry", "Zoe", "James", "Ruby", "Leo", "Sophie", "Mason", "Ella", "Thomas",
               "Priya", "Wei", "Fatima", "Diego", "Amara", "Kenji"]
LAST_NAMES = ["Nguyen", "Smith", "Patel", "Chen", "Brown", "Kumar", "Wilson", "Singh", "Taylor", "Lee", "Anderson", "Khan",
              "Martin", "Zhang", "Clarke", "O'Brien", "Ferreira", "Novak", "Rossi", "Dubois"]

CONTROL_LIBRARY = [
    ("CTL-01", "Documented model card completed", "Model Risk", "Standard fields covering purpose, data, performance, limitations and owner.", "Low;Medium;High;Critical"),
    ("CTL-02", "Data card / data lineage documented", "Data Governance", "Source, classification, consent basis and retention documented for all training/inference data.", "Medium;High;Critical"),
    ("CTL-03", "Privacy impact assessment completed", "Privacy", "PIA/DPIA completed for any use of personal or special-category data.", "Medium;High;Critical"),
    ("CTL-04", "Security assessment completed", "Security", "Access controls, encryption and vendor security posture assessed.", "Medium;High;Critical"),
    ("CTL-05", "Fairness / bias assessment completed", "Responsible AI", "Outcome parity checked across relevant monitored segments.", "High;Critical"),
    ("CTL-06", "Human-in-the-loop oversight defined", "Human Oversight", "A named human checkpoint exists before an adverse or high-impact action is taken.", "Medium;High;Critical"),
    ("CTL-07", "Override / escalation path documented", "Human Oversight", "Front-line staff have a documented path to challenge or override a system output.", "Low;Medium;High;Critical"),
    ("CTL-08", "Explainability method available to reviewers", "Responsible AI", "Reason codes or feature attribution available for any adverse decision.", "High;Critical"),
    ("CTL-09", "Vendor AI risk assessment completed", "Vendor Management", "Vendor security, sub-processor and contractual AI clauses reviewed.", "Medium;High;Critical"),
    ("CTL-10", "Monitoring thresholds and alerting configured", "Monitoring", "Drift, accuracy and availability thresholds defined with an accountable owner.", "Medium;High;Critical"),
    ("CTL-11", "Incident response runbook defined", "Monitoring", "Defined severity levels, SLAs and escalation contacts for AI-related incidents.", "Medium;High;Critical"),
    ("CTL-12", "Retraining / reassessment criteria documented", "Model Risk", "Clear trigger conditions for retraining, recalibration or retirement.", "High;Critical"),
    ("CTL-13", "Prohibited-use statement documented", "Responsible AI", "Explicit statement of use cases the system must not be applied to.", "High;Critical"),
    ("CTL-14", "Data minimisation reviewed", "Privacy", "Only the data necessary for the stated purpose is collected or accessed.", "Medium;High;Critical"),
    ("CTL-15", "Business sponsor approval on file", "Governance Process", "Named accountable business sponsor has signed off on the use case.", "Low;Medium;High;Critical"),
    ("CTL-16", "AI Governance Board approval on file", "Governance Process", "Board-level approval recorded for the highest-risk use cases.", "Critical"),
    ("CTL-17", "Retention and disposal schedule applied", "Data Governance", "Retention period defined and enforced for inference inputs and outputs.", "Medium;High;Critical"),
    ("CTL-18", "Access control matrix current", "Security", "Role-based access to the system and its data is documented and reviewed.", "Low;Medium;High;Critical"),
    ("CTL-19", "Output review / spot-check sampling in place", "Human Oversight", "A sampling regime checks generative or automated outputs for quality and safety.", "Medium;High;Critical"),
    ("CTL-20", "Foundation model provenance recorded", "Vendor Management", "Underlying foundation model, version and provider recorded for generative systems.", "Medium;High;Critical"),
]

STATUS_CASE_NOISE = ["Active", "active", "ACTIVE ", " Active", "Piloting", "piloting", "Retired", "retired ",
                      "Shadow / Unmanaged", "shadow / unmanaged", "Proposed", "proposed"]


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def _dates_between(rng, start: str, end: str, n: int) -> pd.DatetimeIndex:
    start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
    span = (end_ts - start_ts).days
    return pd.to_datetime(start_ts) + pd.to_timedelta(rng.integers(0, span, n), unit="D")


def _noisy_status(rng, clean_value: str, noise_rate: float = 0.10) -> str:
    """Return the canonical status most of the time, a case/whitespace variant otherwise."""
    if rng.random() >= noise_rate:
        return clean_value
    variants = {"Active": ["active", "ACTIVE ", " Active"], "Piloting": ["piloting", " Piloting"],
                "Retired": ["retired ", "RETIRED"], "Shadow / Unmanaged": ["shadow / unmanaged", "Shadow/Unmanaged"],
                "Proposed": ["proposed", "PROPOSED"]}
    return rng.choice(variants.get(clean_value, [clean_value]))


def generate_register(n_use_cases: int = 260, seed: int = SEED_DEFAULT) -> dict[str, pd.DataFrame]:
    rng = _rng(seed)

    business_units = pd.DataFrame(BUSINESS_UNITS, columns=["business_unit_id", "business_unit_name", "division", "executive_sponsor", "region"])

    n_owners = 70
    owner_ids = [f"OWN-{i:04d}" for i in range(1, n_owners + 1)]
    owner_bu = rng.choice(business_units.business_unit_id, n_owners)
    owner_names = [f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}" for _ in range(n_owners)]
    roles = rng.choice(["Product Owner", "Business Unit Lead", "Data Science Lead", "Operations Manager", "AI Risk Analyst", "Engineering Lead"], n_owners)
    owners = pd.DataFrame({
        "owner_id": owner_ids, "owner_name": owner_names, "role_title": roles,
        "business_unit_id": owner_bu,
        "email": [f"{n.lower().replace(' ', '.')}@enterprise.example" for n in owner_names],
        "is_active": rng.choice([True, True, True, True, False], n_owners),
    })

    vendors = pd.DataFrame(VENDORS, columns=["vendor_id", "vendor_name", "vendor_type", "hq_country", "publicly_listed", "dpa_signed", "iso27001_or_soc2"])

    systems = pd.DataFrame(AI_SYSTEMS, columns=["system_name", "system_type", "vendor_id", "business_unit_id", "hosting", "foundation_model_family", "status"])
    systems.insert(0, "system_id", [f"SYS-{i:04d}" for i in range(1, len(systems) + 1)])
    first_deployed = _dates_between(rng, "2019-01-01", "2026-06-01", len(systems))
    systems["first_deployed_date"] = first_deployed.date.astype(str)
    systems["status"] = [_noisy_status(rng, s, 0.08) for s in systems["status"]]

    # model_versions — only for systems that are not pure vendor SaaS copilots/chatbots
    version_rows = []
    vcounter = 1
    for _, s in systems.iterrows():
        if s.system_type in ("Predictive model", "Automated decision system") or (s.system_type == "Generative AI" and s.vendor_id is None):
            n_versions = int(rng.integers(1, 4))
            base_date = pd.Timestamp(s.first_deployed_date)
            for v in range(n_versions):
                release = base_date + pd.DateOffset(months=v * 8)
                status = "Retired" if v < n_versions - 1 else rng.choice(["Champion", "Challenger"], p=[0.8, 0.2])
                version_rows.append({
                    "model_version_id": f"MV-{vcounter:05d}", "system_id": s.system_id,
                    "version_label": f"{v + 1}.{int(rng.integers(0, 9))}.0",
                    "release_date": release.date().isoformat(),
                    "version_status": status,
                    "training_data_period": f"{release.year - 1}-{(release.year - 1) + 1}",
                    "performance_notes": rng.choice([
                        "Meets validation floor; no conditions.",
                        "Approved with monitoring condition on subgroup performance.",
                        "Recalibration required within two quarters.",
                        "Independent validation pending.",
                    ]),
                })
                vcounter += 1
    model_versions = pd.DataFrame(version_rows)

    # ---- use cases -------------------------------------------------------
    autonomy_levels = ["Human-in-the-loop", "Human-on-the-loop", "Fully automated"]
    sensitivity_levels = ["None or public", "Internal business data", "Personal information", "Special category / biometric / health / minors"]
    scale_levels = ["Pilot (<100 users)", "Department (100-1000 users)", "Enterprise-wide (1000-10000 users)", "External / mass-market (>10000 users)"]
    explain_levels = ["Fully interpretable (rules or scorecard)", "Interpretable ML with explainability tooling",
                       "Complex ML without explainability tooling", "Opaque / generative / foundation model"]
    vendor_dep_levels = ["In-house built", "Vendor-configured on owned data", "Vendor black-box / SaaS AI", "Embedded copilot outside org control"]

    override_snippets = [
        "pilot exploring a social scoring style aggregate trust index across customer segments",
        "concept relying on biometric identification of employees for building access analytics",
        "unreviewed browser-extension chatbot with covert manipulation of upsell prompts flagged by a staff member",
    ]

    rows = []
    uc_counter = 1
    system_list = systems.to_dict("records")
    # distribute use cases across systems, weighted so vendor/genai/shadow systems get 2-7, niche ones 1-3
    weights = rng.integers(1, 7, len(system_list))
    weights = np.maximum(weights, 1)
    alloc = np.floor(weights / weights.sum() * n_use_cases).astype(int)
    alloc[alloc == 0] = 1
    while alloc.sum() > n_use_cases:
        alloc[np.argmax(alloc)] -= 1
    while alloc.sum() < n_use_cases:
        alloc[np.argmin(alloc)] += 1

    for sys_idx, sys_row in enumerate(system_list):
        bu = sys_row["business_unit_id"]
        templates = DECISION_TEMPLATES.get(bu, DECISION_TEMPLATES["BU-09"])
        n_for_system = int(alloc[sys_idx])
        chosen_idx = rng.choice(len(templates), size=n_for_system, replace=n_for_system > len(templates))
        for t_idx in chosen_idx:
            decision_supported, stakeholder_group, impact_type = templates[t_idx]
            is_genai = sys_row["system_type"] in ("Generative AI", "Copilot / Assistant", "Chatbot")
            is_shadow = "Shadow" in sys_row["status"] or "shadow" in sys_row["status"].lower()
            is_vendor = sys_row["vendor_id"] is not None

            autonomy = rng.choice(autonomy_levels, p=[0.55, 0.30, 0.15] if not is_genai else [0.75, 0.20, 0.05])
            if sys_row["system_type"] == "Automated decision system":
                autonomy = rng.choice(autonomy_levels, p=[0.30, 0.35, 0.35])
            sensitivity = rng.choice(sensitivity_levels, p=[0.10, 0.25, 0.45, 0.20])
            scale = rng.choice(scale_levels, p=[0.20, 0.30, 0.32, 0.18])
            explainability = rng.choice(explain_levels, p=[0.30, 0.10, 0.10, 0.50]) if is_genai else rng.choice(explain_levels, p=[0.35, 0.35, 0.25, 0.05])
            vendor_dep = rng.choice(vendor_dep_levels, p=[0.05, 0.15, 0.55, 0.25]) if is_vendor else "In-house built"
            if is_shadow:
                vendor_dep = "Embedded copilot outside org control" if rng.random() < 0.7 else "Vendor black-box / SaaS AI"
                autonomy = rng.choice(autonomy_levels, p=[0.2, 0.3, 0.5])
                scale = rng.choice(scale_levels, p=[0.4, 0.35, 0.2, 0.05])

            use_case_name = f"{sys_row['system_name']} — {decision_supported}"
            description = (f"{sys_row['system_name']} is used by {bu.replace('BU-', 'business unit ')} to support "
                           f"the following decision: {decision_supported.lower()}. Deployment scale is "
                           f"{scale.lower()} with {autonomy.lower()} oversight.")
            if rng.random() < 0.012:
                description += " Early concept notes reference a " + rng.choice(override_snippets) + "."

            go_live = None
            status = rng.choice(["Active", "Piloting", "Retired", "Proposed"], p=[0.72, 0.12, 0.06, 0.10])
            if is_shadow:
                status = "Shadow / Unmanaged"
            if status != "Proposed":
                go_live = pd.Timestamp(sys_row["first_deployed_date"]) + pd.DateOffset(days=int(rng.integers(0, 400)))

            rows.append({
                "use_case_id": f"UC-{uc_counter:04d}",
                "use_case_name": use_case_name,
                "system_id": sys_row["system_id"],
                "business_unit_id": bu,
                "owner_id": None,
                "description": description,
                "decision_supported": decision_supported,
                "decision_autonomy": autonomy,
                "stakeholder_impact": "Vulnerable individuals or safety/legal/financial/health outcomes" if impact_type in ("Financial", "Health", "Legal") and scale in scale_levels[2:] and rng.random() < 0.35 else ("Consumers" if stakeholder_group in ("Customers", "Consumers", "General Public") else ("Employees" if stakeholder_group in ("Employees",) else ("Consumers" if stakeholder_group == "Job Applicants" else "Internal only"))),
                "data_sensitivity": sensitivity,
                "deployment_scale": scale,
                "explainability": explainability,
                "vendor_dependency": vendor_dep,
                "genai_flag": bool(is_genai),
                "go_live_date": go_live.date().isoformat() if go_live is not None else None,
                "use_case_status": _noisy_status(rng, status, 0.07),
                "risk_tier_manual": None,
                "last_assessment_date": None,
                "stakeholder_group_primary": stakeholder_group,
                "impact_type_primary": impact_type,
                "is_shadow_flag": is_shadow,
            })
            uc_counter += 1
            if len(rows) >= n_use_cases:
                break
        if len(rows) >= n_use_cases:
            break

    use_cases = pd.DataFrame(rows)

    # owners: assign from same business unit, leave ~7% null (ownership gap), shadow systems almost always unowned
    def pick_owner(bu, is_shadow):
        if is_shadow and rng.random() < 0.90:
            return None
        if rng.random() < 0.06:
            return None
        pool = owners[owners.business_unit_id == bu].owner_id.values
        return rng.choice(pool) if len(pool) else None

    use_cases["owner_id"] = [pick_owner(r.business_unit_id, r.is_shadow_flag) for r in use_cases.itertuples()]

    # a small number of exact duplicate use-case names (steward dedup issue) — same system, re-registered by two teams
    dup_candidates = use_cases[~use_cases.is_shadow_flag].sample(min(3, len(use_cases)), random_state=seed)
    for _, d in dup_candidates.iterrows():
        uc_counter += 1
        clone = d.copy()
        clone["use_case_id"] = f"UC-{uc_counter:04d}"
        clone["owner_id"] = None
        use_cases = pd.concat([use_cases, pd.DataFrame([clone])], ignore_index=True)

    # human-reviewed ground truth tier for ~40% of use cases (pre-existing ad hoc assessments)
    # computed independently of the automated policy scale to emulate real-world reviewer judgement,
    # then lightly correlated with the true risk drivers so agreement is realistic, not perfect.
    def approx_manual_tier(r):
        score = 0
        score += {"Human-in-the-loop": 0, "Human-on-the-loop": 8, "Fully automated": 18}[r.decision_autonomy]
        score += {"Internal only": 0, "Employees": 8, "Consumers": 15, "Vulnerable individuals or safety/legal/financial/health outcomes": 24}[r.stakeholder_impact]
        score += {"None or public": 0, "Internal business data": 6, "Personal information": 13, "Special category / biometric / health / minors": 19}[r.data_sensitivity]
        score += {"Pilot (<100 users)": 0, "Department (100-1000 users)": 5, "Enterprise-wide (1000-10000 users)": 9, "External / mass-market (>10000 users)": 14}[r.deployment_scale]
        score += {"Fully interpretable (rules or scorecard)": 0, "Interpretable ML with explainability tooling": 4, "Complex ML without explainability tooling": 7, "Opaque / generative / foundation model": 11}[r.explainability]
        score += {"In-house built": 0, "Vendor-configured on owned data": 2, "Vendor black-box / SaaS AI": 5, "Embedded copilot outside org control": 7}[r.vendor_dependency]
        score += rng.normal(0, 6)
        if score >= 68:
            return "Critical"
        if score >= 44:
            return "High"
        if score >= 19:
            return "Medium"
        return "Low"

    reviewed_mask = (rng.random(len(use_cases)) < 0.40) & (~use_cases.is_shadow_flag)
    use_cases.loc[reviewed_mask, "risk_tier_manual"] = use_cases.loc[reviewed_mask].apply(approx_manual_tier, axis=1)
    use_cases.loc[reviewed_mask, "last_assessment_date"] = [
        d.date().isoformat() for d in _dates_between(rng, "2025-01-01", "2026-07-01", int(reviewed_mask.sum()))
    ]

    # ---- datasets ----------------------------------------------------
    datasets = pd.DataFrame(DATASET_CATALOGUE, columns=["dataset_name", "data_classification", "contains_pii", "contains_special_category", "source_system"])
    datasets.insert(0, "dataset_id", [f"DS-{i:03d}" for i in range(1, len(datasets) + 1)])
    datasets["retention_period_days"] = rng.choice([365, 730, 1095, 2555, 3650], len(datasets))
    datasets["data_steward_id"] = rng.choice(owners.owner_id, len(datasets))
    miss_class = rng.choice(datasets.index, max(1, len(datasets) // 40), replace=False)
    datasets.loc[miss_class, "data_classification"] = None

    # use_case_datasets bridge — 1-4 plausible datasets per use case based on business unit
    bridge_rows = []
    for r in use_cases.itertuples():
        k = int(rng.integers(1, 4))
        chosen = rng.choice(datasets.dataset_id, size=k, replace=False)
        for ds in chosen:
            bridge_rows.append({"use_case_id": r.use_case_id, "dataset_id": ds,
                                 "access_type": rng.choice(["Read", "Score", "Train", "Write"], p=[0.45, 0.30, 0.15, 0.10])})
    use_case_datasets = pd.DataFrame(bridge_rows)

    # ---- impacted stakeholders -----------------------------------------
    stakeholder_rows = []
    for r in use_cases.itertuples():
        stakeholder_rows.append({"use_case_id": r.use_case_id, "stakeholder_group": r.stakeholder_group_primary,
                                  "impact_type": r.impact_type_primary,
                                  "impact_magnitude": rng.choice(["Low", "Medium", "High"], p=[0.25, 0.45, 0.30])})
        if rng.random() < 0.30:
            stakeholder_rows.append({"use_case_id": r.use_case_id, "stakeholder_group": rng.choice(["Employees", "General Public", "Vendors/Suppliers"]),
                                      "impact_type": rng.choice(["Operational", "Reputational"]),
                                      "impact_magnitude": rng.choice(["Low", "Medium"], p=[0.6, 0.4])})
    impacted_stakeholders = pd.DataFrame(stakeholder_rows)

    control_library = pd.DataFrame(CONTROL_LIBRARY, columns=["control_id", "control_name", "category", "description", "applicable_tiers"])

    # ---- control assessments ---------------------------------------------
    def score_of(r):
        w = {"decision_autonomy": {"Human-in-the-loop": 0, "Human-on-the-loop": 10, "Fully automated": 20},
             "stakeholder_impact": {"Internal only": 0, "Employees": 9, "Consumers": 17, "Vulnerable individuals or safety/legal/financial/health outcomes": 25},
             "data_sensitivity": {"None or public": 0, "Internal business data": 7, "Personal information": 14, "Special category / biometric / health / minors": 20},
             "deployment_scale": {"Pilot (<100 users)": 0, "Department (100-1000 users)": 6, "Enterprise-wide (1000-10000 users)": 10, "External / mass-market (>10000 users)": 15},
             "explainability": {"Fully interpretable (rules or scorecard)": 0, "Interpretable ML with explainability tooling": 4, "Complex ML without explainability tooling": 8, "Opaque / generative / foundation model": 12},
             "vendor_dependency": {"In-house built": 0, "Vendor-configured on owned data": 3, "Vendor black-box / SaaS AI": 6, "Embedded copilot outside org control": 8}}
        return sum(w[f][getattr(r, f)] for f in w)

    def tier_of(score, description):
        override_kw = ["social scoring", "biometric identification", "covert manipulation"]
        if any(k in description.lower() for k in override_kw):
            return "Critical"
        if score >= 70:
            return "Critical"
        if score >= 45:
            return "High"
        if score >= 20:
            return "Medium"
        return "Low"

    # Required-documentation controls per tier (mirrors configs/governance_policy.yml
    # `required_documentation`, mapped to control IDs the same way
    # python/models/documentation_gap_detector.py maps them). A single per-use-case
    # "diligence roll" decides whether the required set is fully implemented together
    # (the realistic pattern: a well-run assessment closes out its checklist as a unit)
    # or only partially — rather than treating each control as an independent coin
    # flip, which would make full compliance on a multi-item Critical checklist
    # implausibly rare.
    REQUIRED_CONTROL_IDS = {
        "Critical": ["CTL-01", "CTL-02", "CTL-03", "CTL-04", "CTL-05", "CTL-06", "CTL-09"],
        "High": ["CTL-01", "CTL-02", "CTL-03", "CTL-04", "CTL-06"],
        "Medium": ["CTL-01", "CTL-03", "CTL-06"],
        "Low": ["CTL-01"],
    }
    NON_COMPLIANCE_PROBABILITY = {"Critical": 0.68, "High": 0.50, "Medium": 0.32, "Low": 0.10}

    assess_rows = []
    approval_rows = []
    review_rows = []
    oversight_rows = []
    a_counter = 1
    ap_counter = 1
    for r in use_cases.itertuples():
        auto_score = score_of(r)
        tier = tier_of(auto_score, r.description)
        applicable = control_library[control_library.applicable_tiers.str.contains(tier)]
        required_ids = set(REQUIRED_CONTROL_IDS[tier])
        fully_compliant = (not r.is_shadow_flag) and (rng.random() >= NON_COMPLIANCE_PROBABILITY[tier])
        for c in applicable.itertuples():
            if r.is_shadow_flag:
                break  # shadow/unmanaged systems carry no formal assessment record at all
            is_required = c.control_id in required_ids
            if is_required and fully_compliant:
                cstatus = "Implemented"
            elif is_required:
                roll = rng.random()
                cstatus = "Implemented" if roll < 0.25 else ("In progress" if roll < 0.55 else "Not started")
            else:
                if rng.random() >= 0.85:
                    continue  # non-required control not yet picked up this cycle
                roll = rng.random()
                base = 0.75 if fully_compliant else 0.45
                cstatus = "Implemented" if roll < base else ("In progress" if roll < base + 0.15 else ("Not started" if roll < base + 0.25 else "Not applicable"))
            assess_rows.append({
                "assessment_id": f"CA-{a_counter:05d}", "use_case_id": r.use_case_id, "control_id": c.control_id,
                "assessment_status": cstatus, "evidence_reference": f"EVID-{a_counter:05d}" if cstatus == "Implemented" else None,
                "assessed_by": rng.choice(owners.owner_id), "assessed_date": (pd.Timestamp("2025-01-01") + pd.to_timedelta(int(rng.integers(0, 570)), unit="D")).date().isoformat(),
            })
            a_counter += 1

        # approvals — required stage set scales with tier
        stages = {"Critical": ["Business Sponsor", "Data Protection", "Security", "AI Governance Board"],
                  "High": ["Business Sponsor", "Data Protection", "Security"],
                  "Medium": ["Business Sponsor", "Data Protection"],
                  "Low": ["Business Sponsor"]}[tier]
        for stage in stages:
            if r.is_shadow_flag:
                continue
            roll = rng.random()
            decision = "Approved" if roll < 0.66 else ("Approved with conditions" if roll < 0.86 else ("Pending" if roll < 0.95 else "Rejected"))
            approval_rows.append({
                "approval_id": f"APR-{ap_counter:05d}", "use_case_id": r.use_case_id, "approval_stage": stage,
                "approver_id": rng.choice(owners.owner_id), "decision": decision,
                "decision_date": (pd.Timestamp("2025-01-01") + pd.to_timedelta(int(rng.integers(0, 570)), unit="D")).date().isoformat() if decision != "Pending" else None,
                "conditions": "Quarterly monitoring review required" if decision == "Approved with conditions" else None,
            })
            ap_counter += 1

        # review schedule — dates are generated relative to a fixed "as of" reference
        # date so the overdue/on-schedule mix is a controlled, realistic snapshot
        # rather than an artefact of the random last-review date landing arbitrarily
        # far in the past.
        cadence = {"Critical": 90, "High": 180, "Medium": 365, "Low": 730}[tier]
        as_of = pd.Timestamp("2026-08-01")
        if r.is_shadow_flag and rng.random() < 0.85:
            last_review, next_review = pd.NaT, pd.NaT
        else:
            roll = rng.random()
            if roll < 0.68:
                next_review = as_of + pd.Timedelta(days=int(rng.integers(5, max(cadence, 6))))
            elif roll < 0.85:
                next_review = as_of - pd.Timedelta(days=int(rng.integers(1, 31)))
            else:
                next_review = as_of - pd.Timedelta(days=int(rng.integers(31, 200)))
            last_review = next_review - pd.Timedelta(days=cadence)
        review_rows.append({
            "use_case_id": r.use_case_id, "last_review_date": last_review.date().isoformat() if pd.notna(last_review) else None,
            "next_review_date": next_review.date().isoformat() if pd.notna(next_review) else None,
            "review_type": rng.choice(["Scheduled", "Triggered by incident", "Triggered by material change"], p=[0.82, 0.08, 0.10]),
            "reviewer_id": rng.choice(owners.owner_id) if not r.is_shadow_flag else None,
        })

        # human oversight
        if r.is_shadow_flag:
            mech = "None documented"
        else:
            mech = rng.choice(["Human-in-the-loop review", "Override capability", "Random audit sampling", "Escalation path", "None documented"],
                               p=[0.34, 0.24, 0.16, 0.16, 0.10])
        oversight_rows.append({
            "use_case_id": r.use_case_id, "oversight_mechanism": mech,
            "oversight_owner_id": rng.choice(owners.owner_id) if mech != "None documented" else None,
            "last_tested_date": (pd.Timestamp("2025-01-01") + pd.to_timedelta(int(rng.integers(0, 570)), unit="D")).date().isoformat() if mech != "None documented" and rng.random() < 0.75 else None,
            "effective": ("Not tested" if mech == "None documented" else rng.choice(["Yes", "No", "Not tested"], p=[0.68, 0.12, 0.20])),
        })

    control_assessments = pd.DataFrame(assess_rows)
    approvals = pd.DataFrame(approval_rows)
    review_schedule = pd.DataFrame(review_rows)
    human_oversight = pd.DataFrame(oversight_rows)
    # inject a few missing next_review_date values as a genuine DQ defect (distinct from shadow-system nulls)
    dq_missing_idx = review_schedule[review_schedule.next_review_date.notna()].sample(frac=0.03, random_state=seed).index
    review_schedule.loc[dq_missing_idx, "next_review_date"] = None

    # ---- incidents ---------------------------------------------------
    n_incidents = 74
    inc_use_cases = use_cases.sample(n_incidents, replace=True, random_state=seed).reset_index(drop=True)
    sev = rng.choice(["Low", "Medium", "High", "Critical"], n_incidents, p=[0.32, 0.34, 0.24, 0.10])
    category = rng.choice(["Model performance degradation", "Data breach / exposure", "Bias or fairness concern",
                            "Generative AI hallucination / inaccurate output", "Security control failure",
                            "Availability / outage", "Human oversight failure", "Unmanaged / shadow AI discovered"], n_incidents,
                           p=[0.20, 0.08, 0.10, 0.18, 0.09, 0.11, 0.12, 0.12])
    opened = _dates_between(rng, "2024-06-01", "2026-07-25", n_incidents)
    sla_map = {"Low": 336, "Medium": 168, "High": 72, "Critical": 24}
    status = rng.choice(["Open", "Contained", "Closed"], n_incidents, p=[0.14, 0.10, 0.76])
    incidents = pd.DataFrame({
        "incident_id": [f"INC-{i:04d}" for i in range(1, n_incidents + 1)],
        "use_case_id": inc_use_cases.use_case_id.values,
        "system_id": inc_use_cases.system_id.values,
        "opened_date": opened.astype(str),
        "severity": sev,
        "category": category,
        "description": [f"{c} identified for {n}" for c, n in zip(category, inc_use_cases.use_case_name.values)],
        "incident_status": status,
        "sla_hours": [sla_map[s] for s in sev],
    })
    close_delay = pd.to_timedelta(rng.integers(2, 60, n_incidents), unit="D")
    closed_dates = pd.to_datetime(incidents.opened_date) + close_delay
    incidents["closed_date"] = np.where(incidents.incident_status == "Closed", closed_dates.astype(str), None)
    # DQ defect: a handful of "Closed" incidents missing a close date
    closed_mask = incidents.incident_status.eq("Closed")
    missing_close = incidents[closed_mask].sample(frac=0.04, random_state=seed).index
    incidents.loc[missing_close, "closed_date"] = None
    incidents["root_cause"] = rng.choice(["Insufficient monitoring coverage", "Vendor configuration change", "Training data drift",
                                           "Missing human review step", "Prompt/response not validated", "Access control gap",
                                           "Undocumented deployment", "Under investigation"], n_incidents)

    # ---- monitoring results (weekly, last 16 weeks, production systems only) -----
    monitored_systems = systems[systems.status.str.strip().str.lower().isin(["active"])]
    metric_rows = []
    m_counter = 1
    weeks = pd.date_range(end="2026-07-27", periods=16, freq="W-MON")
    for _, s in monitored_systems.iterrows():
        base_acc = rng.uniform(0.80, 0.93)
        drift_trend = rng.choice([0, 0, 0, 1], p=[0.7, 0.15, 0.1, 0.05])  # a few systems trend toward drift
        for wi, wk in enumerate(weeks):
            acc = base_acc - (0.004 * wi * drift_trend) + rng.normal(0, 0.01)
            psi = max(0.01, rng.normal(0.05 + 0.01 * wi * drift_trend, 0.02))
            availability = min(100, max(90, rng.normal(99.4 - (0.15 if drift_trend else 0), 0.6)))
            latency = max(80, rng.normal(420 + (60 if drift_trend else 0), 90))
            override_rate = max(0, rng.normal(9 + (6 if drift_trend else 0), 4))
            for metric_name, value in [("accuracy", acc), ("prediction_drift_psi", psi), ("availability_pct", availability),
                                        ("latency_ms", latency), ("override_rate_pct", override_rate)]:
                metric_rows.append({"monitoring_id": f"MON-{m_counter:06d}", "system_id": s.system_id,
                                     "metric_date": wk.date().isoformat(), "metric_name": metric_name, "metric_value": round(float(value), 4)})
                m_counter += 1
    monitoring_results = pd.DataFrame(metric_rows)

    # ---- vendor risk assessments -------------------------------------
    vra_rows = []
    va_counter = 1
    for _, v in vendors.iterrows():
        if rng.random() < 0.08:
            continue  # a couple of vendors have never been assessed — a genuine control gap
        assess_date = pd.Timestamp("2024-06-01") + pd.to_timedelta(int(rng.integers(0, 600)), unit="D")
        rating = rng.choice(["Low risk", "Medium risk", "High risk"], p=[0.35, 0.45, 0.20] if v.iso27001_or_soc2 else [0.15, 0.40, 0.45])
        vra_rows.append({
            "assessment_id": f"VRA-{va_counter:04d}", "vendor_id": v.vendor_id, "assessment_date": assess_date.date().isoformat(),
            "security_rating": rating,
            "data_residency": rng.choice(["Australia", "United States", "Singapore", "European Union", "Not disclosed"], p=[0.35, 0.30, 0.12, 0.13, 0.10]),
            "sub_processor_disclosed": bool(rng.random() < (0.85 if v.iso27001_or_soc2 else 0.55)),
            "contract_ai_clauses": bool(rng.random() < (0.80 if v.dpa_signed else 0.30)),
            "risk_notes": rng.choice(["No material findings", "Sub-processor list requires refresh", "Pending updated SOC 2 report",
                                       "Data residency outside approved regions", "Contract lacks explicit AI-use clauses"]),
            "next_assessment_due": (assess_date + pd.DateOffset(months=12)).date().isoformat(),
        })
        va_counter += 1
    vendor_risk_assessments = pd.DataFrame(vra_rows)

    # ---- exception register -------------------------------------------
    exception_candidates = use_cases[~use_cases.is_shadow_flag].sample(16, random_state=seed)
    exc_rows = []
    for i, (_, r) in enumerate(exception_candidates.iterrows(), start=1):
        opened = pd.Timestamp("2025-01-01") + pd.to_timedelta(int(rng.integers(0, 500)), unit="D")
        exc_rows.append({
            "exception_id": f"EXC-{i:03d}", "use_case_id": r.use_case_id,
            "exception_type": rng.choice(["Deferred control implementation", "Time-limited pilot waiver",
                                           "Legacy system grandfathering", "Vendor assessment in progress"]),
            "justification": rng.choice(["Remediation plan agreed with target date", "Low-volume pilot with compensating manual review",
                                          "System scheduled for replacement within 12 months", "Awaiting vendor SOC 2 renewal"]),
            "approved_by": rng.choice(owners.owner_id),
            "expiry_date": (opened + pd.DateOffset(months=int(rng.integers(3, 12)))).date().isoformat(),
            "exception_status": rng.choice(["Active", "Expired", "Closed"], p=[0.55, 0.20, 0.25]),
        })
    exceptions = pd.DataFrame(exc_rows)

    use_cases = use_cases.drop(columns=["stakeholder_group_primary", "impact_type_primary", "is_shadow_flag"])

    return {
        "business_units": business_units, "owners": owners, "vendors": vendors, "ai_systems": systems,
        "model_versions": model_versions, "ai_use_cases": use_cases, "datasets": datasets,
        "use_case_datasets": use_case_datasets, "impacted_stakeholders": impacted_stakeholders,
        "control_library": control_library, "control_assessments": control_assessments, "approvals": approvals,
        "review_schedule": review_schedule, "human_oversight": human_oversight, "incidents": incidents,
        "monitoring_results": monitoring_results, "vendor_risk_assessments": vendor_risk_assessments,
        "exceptions": exceptions,
    }


def write_raw(data: dict[str, pd.DataFrame], raw_root: Path, reference_root: Path) -> None:
    raw_root.mkdir(parents=True, exist_ok=True)
    reference_root.mkdir(parents=True, exist_ok=True)
    reference_only = {"control_library"}
    for name, frame in data.items():
        target = reference_root if name in reference_only else raw_root
        frame.to_csv(target / f"{name}.csv", index=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate the synthetic AI governance register.")
    parser.add_argument("--use-cases", type=int, default=260)
    parser.add_argument("--seed", type=int, default=SEED_DEFAULT)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    dataset = generate_register(args.use_cases, args.seed)
    write_raw(dataset, args.root / "data/raw", args.root / "data/reference")
    print(f"Generated {len(dataset['ai_use_cases'])} use cases across {len(dataset['ai_systems'])} AI systems.")
