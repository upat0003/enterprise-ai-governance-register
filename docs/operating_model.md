# Target-State Operating Model

## Governance structure

```mermaid
flowchart TD
  Board["AI Governance Board\napproves Critical-tier use cases,\nowns policy config"] --> Committee["Divisional AI Risk Committee\napproves High-tier use cases"]
  Committee --> BUOwner["Business Unit Owner\naccountable for use-case registration,\nBusiness Sponsor approval stage"]
  Board --> DPO["Data Protection Officer\nPrivacy stage approval"]
  Board --> Security["Security domain\nSecurity stage approval"]
  Board --> VRM["Vendor Risk Management\nvendor assessments"]
  BUOwner --> GovOffice["AI Governance Office\nadministers register, runs pipeline,\ntriages alerts, chases overdue reviews"]
```

## RACI by activity

| Activity | Business Unit Owner | AI Governance Office | Data Protection Officer | Security | AI Governance Board | Vendor Risk Management |
|---|---|---|---|---|---|---|
| Register new use case | A/R | C | I | I | I | I |
| Risk classification | I | R | I | I | I | I |
| Control assessment | R | A | C (privacy controls) | C (security controls) | I | C (vendor controls) |
| Business Sponsor approval | R/A | I | I | I | I | I |
| Data Protection approval | I | I | R/A | I | I | I |
| Security approval | I | I | I | R/A | I | I |
| AI Governance Board approval (Critical only) | I | C | C | C | R/A | I |
| Vendor risk assessment | I | I | I | C | I | R/A |
| Review cadence tracking | I | R/A | I | I | I | I |
| Incident triage | R (business impact) | A | C (if privacy) | C (if security) | I (Critical only) | C (if vendor) |
| Exception approval | R | A | C | C | I (Critical only) | I |

R = Responsible, A = Accountable, C = Consulted, I = Informed.

## Cadence

| Activity | Cadence |
|---|---|
| Critical-tier use case review | Every 90 days |
| High-tier use case review | Every 180 days |
| Medium-tier use case review | Every 365 days |
| Low-tier use case review | Every 730 days |
| Vendor risk reassessment | Annual, or on material contract change |
| Portfolio KPI reporting to AI Governance Board | Monthly |
| Shadow AI discovery sweep (procurement/expense review) | Quarterly |
| Data quality rule scoring | Every pipeline run (recommended: weekly in production) |
| Model/system operational monitoring | Weekly, automated |

## Escalation and exception handling

1. A control gap or overdue review generates an entry in `governance_alerts.csv`.
2. The AI Governance Office triages: assign remediation owner and target date, or raise an
   **exception** (`governance/risk_register.md` process; recorded in `exceptions.csv`) with a
   named approver and an expiry date — exceptions are time-limited by design and re-triaged
   automatically once expired.
3. Critical-severity incidents escalate directly to the AI Governance Board within the 24-hour
   SLA in `configs/monitoring.yml`.
4. Systems retiring or being decommissioned move through a **retirement workflow**: final
   review, data disposal per `datasets.retention_period_days`, and closure of any open control
   assessments as Not applicable with a documented reason.

## Retirement workflow

```mermaid
flowchart LR
  Active --> Decision["Decommission decision\n(business or technical)"] --> FinalReview["Final risk/control review"] --> DataDisposal["Apply retention/disposal schedule"] --> Closeout["Close open controls & approvals as Not applicable"] --> Retired
```

## Mobile / on-the-go access note

Business Unit Owners and system owners primarily need the **Review Status** and **Model
Monitoring** pages on mobile between meetings; both are designed with a single-column KPI
stack and one primary visual per screen so they reflow cleanly to a Power BI mobile phone
layout (see `powerbi/dashboard_specification.md -> Mobile layout`).
