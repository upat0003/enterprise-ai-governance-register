# Architecture

## Platform overview

```mermaid
flowchart TD
  subgraph Source["Source signals"]
    A1["Use-case intake forms"]
    A2["Vendor contracts and DPAs"]
    A3["HR/IT asset and procurement registers"]
    A4["Model and system monitoring feeds"]
  end
  subgraph Bronze["Bronze — raw, immutable"]
    B["18 landed extracts\n(business units, owners, vendors, systems,\nuse cases, datasets, controls, approvals,\nreviews, incidents, monitoring, ...)"]
  end
  subgraph Silver["Silver — conformed"]
    C["Standardised status values\nReferential-integrity flags\nData-quality rule scoring"]
  end
  subgraph Logic["Governance-assist logic (deterministic)"]
    D1["Risk feature scoring"]
    D2["Risk tier classifier"]
    D3["Control recommender"]
    D4["Documentation gap detector"]
    D5["Review scheduler"]
    D6["Policy compliance checker"]
    D7["Model-card summariser"]
    D8["Risk-signal text extractor"]
  end
  subgraph Gold["Gold — star schema"]
    E["dim_use_case, dim_system, dim_owner,\ndim_vendor, dim_dataset, dim_control,\nfact_control_assessment, fact_review_schedule,\nfact_incident, fact_monitoring,\nfact_vendor_risk_assessment"]
  end
  subgraph BI["Power BI"]
    F["8-page governance report\nsemantic model + DAX measures"]
  end
  A1 & A2 & A3 & A4 --> B --> C --> D1 --> D2 --> D3 & D4 & D5 & D6 & D7 & D8 --> E --> F
```

Local execution runs entirely on DuckDB (`data/processed/governance_register.duckdb`) and
plain pandas/Python. The table boundaries and layer names map directly onto a Microsoft Fabric
deployment: bronze → Lakehouse raw zone populated by Data Factory; silver → Lakehouse
conformed tables or a Fabric Warehouse, built by the same dbt project in `dbt/`; gold → Fabric
Warehouse star schema; Power BI connects live to gold via Direct Lake or import mode.

## Layer responsibilities

| Layer | Responsibility | Implementation here | Fabric equivalent |
|---|---|---|---|
| Bronze | Immutable landing of source extracts | `python/ingestion/`, `sql/bronze/` | Lakehouse raw zone, Data Factory copy activity |
| Silver | Conformance, standardisation, DQ scoring | `python/transformation/build_silver.py`, `sql/silver/`, `dbt/models/staging` | Lakehouse conformed tables or Warehouse staging, dbt-on-Fabric |
| Feature | Risk sub-score computation | `python/features/risk_features.py`, `dbt/models/intermediate` | Warehouse intermediate models |
| Governance-assist logic | Deterministic classification, gap detection, recommendation | `python/models/`, `python/monitoring/`, `python/governance/` | Fabric notebook / Data Factory pipeline activity |
| Gold | Star schema for reporting | `python/transformation/build_gold.py`, `sql/gold/`, `dbt/models/marts` | Fabric Warehouse gold schema |
| Presentation | Executive and operational reporting | `powerbi/` | Power BI over Direct Lake / import |

## Data flow — a single use case's lifecycle

```mermaid
sequenceDiagram
    participant BU as Business unit
    participant Reg as Register (intake)
    participant Cls as Risk classifier
    participant Gov as Governance office
    participant BI as Power BI

    BU->>Reg: Register new AI use case (attributes, description)
    Reg->>Cls: Feature scores computed
    Cls->>Cls: Composite score -> tier (+ keyword override check)
    Cls->>Gov: Risk tier, recommended controls, required approvals
    Gov->>Reg: Control assessments, approvals, review schedule recorded
    Reg->>BI: Gold layer refresh
    BI->>Gov: Dashboards surface gaps, overdue reviews, alerts
    Gov->>BU: Remediation actions assigned
```

## Governance workflow — approval and control lifecycle

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> RiskClassified: intake attributes captured
    RiskClassified --> ControlsAssessed: control library lookup
    ControlsAssessed --> PendingApproval: documentation complete
    ControlsAssessed --> Remediation: gaps identified
    Remediation --> ControlsAssessed
    PendingApproval --> Approved: all required stages signed off
    PendingApproval --> Rejected
    Approved --> Active
    Active --> UnderReview: cadence due or incident-triggered
    UnderReview --> Active: review passed
    UnderReview --> Remediation: findings identified
    Active --> Retired
    Rejected --> [*]
    Retired --> [*]
```

## AI/model lifecycle — the deterministic governance-assist logic

```mermaid
flowchart LR
  Policy["Policy config\n(configs/governance_policy.yml)"] --> Score["Feature scoring"]
  Score --> Classify["Tier classification\n+ keyword override"]
  Classify --> Validate["Evaluate vs human-reviewed sample\n(accuracy, confusion matrix)"]
  Validate --> Review["Human governance analyst review"]
  Review -->|approve| Publish["Published to register / Power BI"]
  Review -->|reject / adjust| Policy
  Publish --> Monitor["Re-evaluate each pipeline run;\nreassess policy on material drift"]
  Monitor --> Policy
```

## Why DuckDB locally, Fabric conceptually

DuckDB gives an embedded, zero-infrastructure warehouse that supports the same SQL a Fabric
Warehouse or Synapse-style engine would run, so `sql/` and `dbt/` translate with minimal
change. This keeps the project runnable end-to-end in under a minute on a laptop while staying
honest about what a production deployment would look like.
