# Data Catalogue

Scope: all datasets referenced by an AI use case in the register, plus the register's own
operational tables. This catalogue is the single place a steward, privacy officer or auditor
goes to find what a dataset is, who owns it, how sensitive it is, and which use cases touch it.

## Critical data elements

The following fields are designated critical data elements (CDEs) — errors or gaps in these
propagate directly into risk classification, approvals or regulatory reporting, so they carry
the highest data-quality bar in `governance/data_quality_rules.yml`.

| Critical data element | Table | Why it is critical | Steward |
|---|---|---|---|
| `use_case_id` | `ai_use_cases` | Primary key joining every governance fact to a use case | Governance Data Steward |
| `owner_id` | `ai_use_cases` | Drives the accountability KPI and approval routing | AI Governance Office |
| `risk_tier_auto` / `risk_tier_manual` | derived / `ai_use_cases` | Drives control requirements, approval authority and review cadence | AI Governance Office |
| `data_classification` | `datasets` | Drives access-control and privacy control requirements | Data Governance |
| `next_review_date` | `review_schedule` | Drives the overdue-review KPI and automated reminders | AI Governance Office |
| `vendor_id` | `ai_systems`, `vendor_risk_assessments` | Drives vendor concentration and third-party risk exposure | Vendor Risk Management |

## Business dataset catalogue

| Dataset | Classification | Contains PII | Special category | Source system | Retention |
|---|---|---|---|---|---|
| Customer application data | Confidential | Yes | No | Origination platform | 7 years |
| Bureau and credit attributes | Restricted | Yes | No | External bureau feed | 7 years |
| Employee HR records | Restricted | Yes | No | HR information system | 7 years |
| Resume and application data | Confidential | Yes | No | Applicant tracking system | 3 years |
| Interview recordings and transcripts | Restricted | Yes | No | Interview platform | 1 year |
| Insurance claims records | Confidential | Yes | Yes | Claims platform | 7 years |
| Customer identity documents | Restricted | Yes | No | Onboarding platform | 7 years |
| Contact centre call recordings | Restricted | Yes | No | Telephony platform | 1 year |
| Employee productivity telemetry | Restricted | Yes | No | Workplace analytics tool | 1 year |
| Social media public posts | Public | No | No | Social listening tool | 3 years |

Full list with retention periods and data-steward assignment: `data/raw/datasets.csv` (34 datasets,
generated with the same messiness the rest of the register carries — two rows are missing a
classification value, a genuine gap surfaced by `DQ-009`, not concealed).

## Register tables

| Table | Grain | Purpose |
|---|---|---|
| `ai_use_cases` | one row per use case | the core inventory record |
| `ai_systems` | one row per AI system/product | the technical asset a use case runs on |
| `model_versions` | one row per model release | version history for in-house/generative models |
| `datasets` | one row per dataset | data classification, PII flag, retention |
| `use_case_datasets` | use case × dataset | which use cases read/write/train/score which data |
| `impacted_stakeholders` | use case × stakeholder group | who is affected and how |
| `control_assessments` | use case × control | control implementation status and evidence |
| `approvals` | use case × approval stage | sign-off record by governance stage |
| `review_schedule` | one row per use case | last/next review date and cadence |
| `human_oversight` | one row per use case | oversight mechanism and whether it has been tested |
| `incidents` | one row per incident | AI-related incident register |
| `monitoring_results` | system × week × metric | operational monitoring time series |
| `vendor_risk_assessments` | one row per vendor assessment | vendor security/contract posture |
| `exceptions` | one row per exception | time-limited control waivers |

## Business glossary

| Term | Definition |
|---|---|
| AI use case | A specific application of an AI system to a business decision or process; the unit the register governs. |
| AI system | The underlying model, product or platform (may support several use cases). |
| Risk tier | Low / Medium / High / Critical classification driving control, approval and review requirements. |
| Shadow / Unmanaged AI | An AI system in active use that entered the estate outside the formal intake process and has no assigned owner or completed assessment. |
| Control | A documented safeguard (e.g. a completed privacy assessment) that a use case must implement, scaled by risk tier. |
| Human oversight mechanism | The specific way a human can review, challenge or override a system's output. |
| Exception | A time-limited, approved waiver of a control requirement, with an expiry date and an accountable approver. |
| Data classification | Public / Internal / Confidential / Restricted sensitivity tier assigned to a dataset. |
