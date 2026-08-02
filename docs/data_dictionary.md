# Data Dictionary

Field-level reference for the raw/bronze extracts in `data/raw/` and `data/reference/`. Silver
and gold transformations are documented in `governance/lineage.md`; Power BI-facing fields are
documented in `powerbi/semantic_model.md`.

## business_units.csv
| Field | Type | Description |
|---|---|---|
| business_unit_id | string | Primary key, e.g. `BU-01` |
| business_unit_name | string | Display name |
| division | string | Consumer / Enterprise Services / Control Functions |
| executive_sponsor | string | Accountable executive title |
| region | string | Operating region |

## owners.csv
| Field | Type | Description |
|---|---|---|
| owner_id | string | Primary key |
| owner_name | string | Full name (synthetic) |
| role_title | string | Job title |
| business_unit_id | string | FK → business_units |
| email | string | Synthetic corporate email |
| is_active | boolean | Whether the owner is still an active employee |

## vendors.csv
| Field | Type | Description |
|---|---|---|
| vendor_id | string | Primary key |
| vendor_name | string | Vendor display name |
| vendor_type | string | Cloud Hyperscaler / AI Platform / Point Solution / Consulting-SI |
| hq_country | string | Vendor headquarters country |
| publicly_listed | boolean | Whether the vendor is publicly listed |
| dpa_signed | boolean | Whether a data processing agreement is on file |
| iso27001_or_soc2 | boolean | Whether the vendor holds a current ISO 27001 or SOC 2 report |

## ai_systems.csv
| Field | Type | Description |
|---|---|---|
| system_id | string | Primary key |
| system_name | string | Display name |
| system_type | string | Predictive model / Generative AI / Copilot-Assistant / Chatbot / Automated decision system / RPA + AI |
| vendor_id | string, nullable | FK → vendors; null if built in-house |
| business_unit_id | string | Primary owning business unit |
| hosting | string | Private cloud / Vendor SaaS / Desktop |
| foundation_model_family | string, nullable | Underlying foundation model, for generative systems |
| first_deployed_date | date | First production deployment date |
| status | string | Active / Piloting / Retired / Shadow / Unmanaged (raw values carry casing noise before silver conformance) |

## model_versions.csv
| Field | Type | Description |
|---|---|---|
| model_version_id | string | Primary key |
| system_id | string | FK → ai_systems |
| version_label | string | Semantic version |
| release_date | date | Version release date |
| version_status | string | Champion / Challenger / Retired |
| training_data_period | string | Period the training data covers |
| performance_notes | string | Free-text validation note |

## ai_use_cases.csv (the core inventory record)
| Field | Type | Description |
|---|---|---|
| use_case_id | string | Primary key |
| use_case_name | string | Display name |
| system_id | string | FK → ai_systems |
| business_unit_id | string | FK → business_units |
| owner_id | string, nullable | FK → owners; null indicates an ownership gap |
| description | string | Free-text description (source for keyword risk extraction) |
| decision_supported | string | The business decision the use case informs |
| decision_autonomy | enum | Human-in-the-loop / Human-on-the-loop / Fully automated |
| stakeholder_impact | enum | Internal only / Employees / Consumers / Vulnerable individuals or safety-legal-financial-health outcomes |
| data_sensitivity | enum | None or public / Internal business data / Personal information / Special category |
| deployment_scale | enum | Pilot / Department / Enterprise-wide / External-mass-market |
| explainability | enum | Fully interpretable / Interpretable with tooling / Complex without tooling / Opaque-generative |
| vendor_dependency | enum | In-house built / Vendor-configured / Vendor black-box / Embedded copilot outside org control |
| genai_flag | boolean | Whether the system is generative AI, a copilot or a chatbot |
| go_live_date | date, nullable | Null for use cases still in Proposed status |
| use_case_status | string | Active / Piloting / Retired / Proposed / Shadow-Unmanaged |
| risk_tier_manual | enum, nullable | Prior human-reviewed tier, where one exists (~35% of the portfolio) |
| last_assessment_date | date, nullable | Date of the prior manual assessment, where one exists |

## datasets.csv
| Field | Type | Description |
|---|---|---|
| dataset_id | string | Primary key |
| dataset_name | string | Display name |
| data_classification | enum, nullable | Public / Internal / Confidential / Restricted |
| contains_pii | boolean | Whether the dataset contains personal information |
| contains_special_category | boolean | Whether the dataset contains special-category data |
| source_system | string | System of record |
| retention_period_days | integer | Retention period |
| data_steward_id | string | FK → owners |

## use_case_datasets.csv (bridge)
| use_case_id, dataset_id, access_type (Read / Write / Train / Score) |

## impacted_stakeholders.csv (bridge)
| use_case_id, stakeholder_group, impact_type, impact_magnitude |

## control_assessments.csv
| assessment_id, use_case_id, control_id, assessment_status (Not started / In progress / Implemented / Not applicable), evidence_reference, assessed_by, assessed_date |

## approvals.csv
| approval_id, use_case_id, approval_stage, approver_id, decision, decision_date, conditions |

## review_schedule.csv
| use_case_id, last_review_date, next_review_date, review_type, reviewer_id |

## human_oversight.csv
| use_case_id, oversight_mechanism, oversight_owner_id, last_tested_date, effective |

## incidents.csv
| incident_id, use_case_id, system_id, opened_date, severity, category, description, incident_status, closed_date, root_cause, sla_hours |

## monitoring_results.csv
| monitoring_id, system_id, metric_date, metric_name (accuracy / prediction_drift_psi / availability_pct / latency_ms / override_rate_pct), metric_value |

## vendor_risk_assessments.csv
| assessment_id, vendor_id, assessment_date, security_rating, data_residency, sub_processor_disclosed, contract_ai_clauses, risk_notes, next_assessment_due |

## exceptions.csv
| exception_id, use_case_id, exception_type, justification, approved_by, expiry_date, exception_status |

## control_library.csv (data/reference — reference data, not a fact table)
| control_id, control_name, category, description, applicable_tiers (semicolon-delimited) |
