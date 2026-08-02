# Semantic Model

Import mode, refreshed by the `python/run_pipeline.py` export step. `Dim Date` is marked as the
date table against `Fact Review Schedule[next_review_date]` and `Fact Monitoring[metric_date]`.
Single-direction one-to-many filters flow from dimensions to facts; `Dim Use Case` is the wide
conformed dimension the report filters against, carrying the computed risk tier and compliance
fields rather than requiring a runtime join for every visual.

| Table | Source file | Grain | Key / relationship |
|---|---|---|---|
| Dim Business Unit | `dim_business_unit.csv` | Business unit | business_unit_id → Dim Use Case, Dim System |
| Dim Owner | `dim_owner.csv` | Owner | owner_id → Dim Use Case, Fact Approval, Fact Control Assessment |
| Dim Vendor | `dim_vendor.csv` | Vendor | vendor_id → Dim System, Fact Vendor Risk Assessment |
| Dim System | `dim_system.csv` | AI system | system_id → Dim Use Case, Fact Monitoring, Fact Incident |
| Dim Dataset | `dim_dataset.csv` | Dataset | dataset_id → Bridge Use Case Dataset |
| Dim Control | `dim_control.csv` | Control | control_id → Fact Control Assessment |
| Dim Use Case | `fact_use_case_register.csv` | Use case (wide, risk-tier + compliance fields included) | use_case_id → all use-case-grain facts |
| Fact Control Assessment | `fact_control_assessment.csv` | Use case × control | use_case_id, control_id |
| Fact Approval | `fact_approval.csv` | Use case × approval stage | use_case_id |
| Fact Review Schedule | (embedded in Dim Use Case) | Use case | use_case_id |
| Fact Incident | `fact_incident.csv` | Incident | incident_id; use_case_id, system_id |
| Fact Monitoring | `fact_monitoring_timeseries.csv` / `_latest.csv` | System × week × metric | system_id, metric_date |
| Fact Vendor Risk Assessment | `fact_vendor_risk_assessment.csv` | Vendor assessment | vendor_id |
| Fact Exception | `fact_exception.csv` | Exception | exception_id; use_case_id |
| Bridge Use Case Dataset | `bridge_use_case_dataset.csv` | Use case × dataset | use_case_id, dataset_id |
| Bridge Impacted Stakeholder | `bridge_impacted_stakeholder.csv` | Use case × stakeholder group | use_case_id |
| Fact Human Oversight | `fact_human_oversight.csv` | Use case | use_case_id |
| Control Recommendations | `control_recommendations.csv` | Use case × control | use_case_id, control_id (unrelated table, used for the Control Gaps drill-through only) |
| Governance Alerts | `governance_alerts.csv` | Alert | use_case_id (nullable — portfolio-level alerts have no use case) |
| KPI Scorecard | `kpi_scorecard.csv` | KPI | kpi (disconnected table, used by the Executive Governance Summary page) |
| Data Quality Results | `data_quality_results.csv` | Rule | rule_id |

## Modelling notes

- Hide technical key columns (`*_id` used only for relationships) from Report View; keep them
  visible in the underlying table for drill-through and tooltip pages.
- Sort `risk_tier_auto` by a hidden numeric column (Low=1, Medium=2, High=3, Critical=4) so
  visuals order correctly without relying on alphabetical sort.
- `Control Recommendations` and `Governance Alerts` are intentionally **not** related to `Dim
  Use Case` in the model — they are used as detail tables behind drill-through pages so their
  many-rows-per-use-case grain doesn't fan out the KPI cards on the main pages.
- Suppress rows where a segment's `use case` count is below 5 on any cross-tabulation involving
  business unit × risk tier, to avoid implying false precision on small cohorts.

## Row-level security roles

| Role | Filter |
|---|---|
| Governance Office (full) | No filter |
| Business Unit Owner | `Dim Business Unit[business_unit_id] = USERPRINCIPALNAME()` lookup table |
| Vendor Risk Management | `Dim System[vendor_id]` is not blank |
| Auditor (read-only) | No filter; report-level "Edit" permissions removed at workspace level |

## Drill-through design

- **Risk Classification → Use Case Detail**: right-click a use case row to see its full
  attribute set, computed sub-scores and classifier evaluation flag (if it has a manual tier).
- **Control Gaps → Control Recommendation Detail**: drill through from a control category to
  the filtered `Control Recommendations` list for that category and risk tier.
- **Review Status → Review History**: drill through to `Fact Approval` and
  `Fact Control Assessment` for full context on why a use case is or isn't ready for its review.
- **Incidents and Exceptions → Incident Detail**: drill through to root cause, SLA and linked
  use case/system.
