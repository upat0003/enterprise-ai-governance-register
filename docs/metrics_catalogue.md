# Metrics Catalogue

Every KPI and dashboard measure in this project, its definition, computation source and owner.
Power BI DAX equivalents are in `powerbi/dax_measures.md`.

| Metric | Definition | Computed by | Threshold / target | Owner |
|---|---|---|---|---|
| Inventory coverage % | Share of known AI systems captured in the register | `python/models/governance_summary_generator.py` | 100% | AI Governance Office |
| Risk tier distribution | Count of use cases per Low/Medium/High/Critical | `python/models/risk_classifier.py` | n/a — descriptive | AI Governance Office |
| Composite risk score % | Weighted sum of six risk factors, 0–100 scale | `python/features/risk_features.py` | Tier thresholds at 20/45/70 | AI Governance Office |
| Classifier agreement rate | Exact-match rate of automated tier vs prior human review | `python/models/risk_classifier.evaluate_against_manual_review` | Review policy if <70% | AI Governance Office |
| Within-one-tier rate | Share of classifications within one tier of human review | same | Review policy if <90% | AI Governance Office |
| Ownership assigned % | Share of use cases with a non-null owner | `governance_summary_generator.build_kpis` | 100% | AI Governance Office |
| Unmanaged AI systems (count) | Distinct systems in Shadow/Unmanaged status | same | ≤2 | AI Governance Office |
| Overdue reviews % | Share of use cases overdue, critically overdue or unscheduled | `python/models/review_scheduler.py` | ≤8% | AI Governance Office |
| Documentation complete % | Share of use cases with all tier-required documents Implemented | `python/models/documentation_gap_detector.py` | ≥88% | AI Governance Office |
| Fully compliant % | Share of use cases passing documentation + approval + oversight checks | `python/models/policy_compliance_checker.py` | n/a — descriptive, tracked over time | AI Governance Office |
| Control gap rate % | 100% − documentation complete % | derived | ≤12% | AI Governance Office |
| Access control compliance % | Share of sensitive dataset access pairs with required security controls | `python/governance/access_control_checker.py` | 100% | Security domain |
| Open incidents (count) | Incidents not in Closed status | raw `incidents.csv` aggregation | Critical incidents inside SLA | AI Governance Office |
| Incident SLA compliance % | Share of closed incidents closed within their severity's SLA hours | `configs/monitoring.yml -> incident_sla_hours` | ≥95% | AI Governance Office |
| Model accuracy / drift / availability / latency / override rate | Weekly system-level operational metrics | `python/monitoring/model_monitoring_metrics.py` | `configs/monitoring.yml -> model_monitoring_thresholds` | System owner |
| Vendor risk exposure | Count of High/Critical use cases per vendor, assessment currency | `sql/analytics/02_vendor_exposure.sql` | Reassess annually | Vendor Risk Management |
| Data quality pass rate | Weighted pass rate across `governance/data_quality_rules.yml` | `python/transformation/build_silver.run_data_quality` | ≥95% overall | Governance Data Steward |

## This cycle's computed values (see `artifacts/run_summary.json` for the authoritative run output)

| Metric | Value |
|---|---|
| Total AI systems / use cases | 55 / 263 |
| Risk tier distribution | Critical 19, High 156, Medium 83, Low 5 |
| Classifier agreement / within-one-tier | 73.6% / 98.9% |
| Ownership assigned | 82.1% |
| Unmanaged AI systems | 5 |
| Overdue reviews | 41.8% |
| Documentation complete | 51.3% |
| Fully compliant | 31.6% |
| Open incidents / Critical open | 22 / 4 |
| Data quality overall pass rate | 96.8% |
