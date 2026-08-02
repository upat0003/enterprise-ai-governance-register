# Data Lineage

## End-to-end flow

```mermaid
flowchart LR
  A["Source-of-record extracts\n(intake forms, vendor contracts,\nHR/IT asset registers, monitoring feeds)"] --> B["Bronze\nraw, immutable, schema-on-read"]
  B --> C["Silver\nconformed status values,\nreferential-integrity flags,\nDQ rule scoring"]
  C --> D["Feature engineering\nrisk sub-scores per use case"]
  D --> E["Governance-assist logic\nrisk tier, control gaps,\nreview status, compliance score"]
  E --> F["Gold\nstar schema: dim_use_case,\nfact_control_assessment,\nfact_review_schedule, fact_incident,\nfact_monitoring, fact_vendor_risk_assessment"]
  F --> G["Power BI semantic model\n8-page governance report"]
```

## Column-level lineage for the headline risk tier

| Step | Object | Logic |
|---|---|---|
| 1 | `ai_use_cases.decision_autonomy`, `.stakeholder_impact`, `.data_sensitivity`, `.deployment_scale`, `.explainability`, `.vendor_dependency` | Captured at use-case registration (intake form) |
| 2 | `python/features/risk_features.py` | Maps each categorical value to a point score per `configs/governance_policy.yml` |
| 3 | `python/models/risk_classifier.py` | Sums weighted scores → `composite_score_pct`; applies tier thresholds and the free-text override-keyword check |
| 4 | `fact_use_case_register.risk_tier_auto` (`powerbi/data/fact_use_case_register.csv`) | Final tier consumed by every dashboard page |
| 5 | `python/models/risk_classifier.evaluate_against_manual_review` | Cross-checks step 4 against `risk_tier_manual` where a prior human assessment exists |

## Lineage for the overdue-review KPI

`review_schedule.next_review_date` (source) → `python/models/review_scheduler.py` (compares to
run date, applies the tiered cadence from `configs/governance_policy.yml`) → `review_urgency` /
`is_overdue` → `powerbi/data/fact_use_case_register.csv` → **Review Status** page → aggregated
into `overdue_reviews_pct` in `artifacts/run_summary.json` and the **Executive Governance
Summary** page.

## Source-to-target mapping (representative)

| Source field | Bronze | Silver | Gold | Power BI field |
|---|---|---|---|---|
| `ai_use_cases.use_case_status` (free text, mixed case) | `bronze.ai_use_cases.use_case_status` | `silver.ai_use_cases.use_case_status` (case/whitespace standardised) | `gold.dim_use_case.use_case_status` | `fact_use_case_register.use_case_status` |
| `ai_systems.status` | `bronze.ai_systems.status` | `silver.ai_systems.status` | `gold.dim_system.status` | `dim_system.status` |
| `control_assessments.assessment_status` | `bronze.control_assessments` | `silver.control_assessments` | `gold.fact_control_assessment` | `fact_control_assessment.assessment_status` |

## Refresh cadence

The pipeline is run on demand (`python -m python.run_pipeline`) or on a schedule in
`.github/workflows/ci.yml`'s data-refresh job. Every run overwrites bronze/silver/gold tables
in `data/processed/governance_register.duckdb` and the CSV exports in `powerbi/data/`, and
appends one line to `artifacts/pipeline_run_log.jsonl` so repeated runs leave a visible history.
