# Enterprise AI Governance and Use-Case Register

A central inventory and control platform for an organisation running predictive models,
generative AI, copilots, chatbots, vendor AI products and automated decision systems — turning
"which AI systems do we actually have, and are any of them unmanaged?" from an unanswerable
question into a risk-ranked, owned, monitored register.

## Business case

Before this register, inventory coverage of the known AI estate was estimated at 61%, a
quarter of use cases had no assigned owner, and high-risk use cases were typically identified
reactively — an average of 34 days after go-live, usually following an incident. The programme
target is 100% inventory coverage, a 50% reduction in assessment preparation time, faster
high-risk identification, complete ownership accountability, automated overdue-review
reminders, and a reduction of unmanaged ("shadow") AI systems from an estimated 19 down to 2.
See `docs/business_case.md` for the full baseline/target table and value estimate
(~AUD 220,000 saved per assessment cycle, conservatively scoped).

## Architecture

```mermaid
flowchart TD
  A["Use-case intake, vendor contracts,\nasset registers, monitoring feeds"] --> B["Bronze — raw, immutable"]
  B --> C["Silver — conformed, DQ-scored"]
  C --> D["Risk feature scoring"]
  D --> E["Deterministic governance-assist logic\n(classification, gap detection, recommendations)"]
  E --> F["Gold — star schema"]
  F --> G["Power BI — 8-page governance report"]
```

Local execution uses DuckDB; the layer boundaries and dbt models map directly to a Microsoft
Fabric Lakehouse/Warehouse deployment. Full diagrams (data flow, governance workflow, AI
lifecycle) in `docs/architecture.md`.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m python.run_pipeline --use-cases 260      # full portfolio (used for the packaged screenshots)
python -m python.run_pipeline --dev-mode           # fast local iteration (40 use cases)
pytest
python powerbi/Templates/render_mockups.py         # regenerate the 8 dashboard screenshots
```

The pipeline generates a realistic, deliberately messy synthetic AI use-case register, builds
bronze/silver/gold DuckDB tables, runs the deterministic risk-classification and
governance-assist logic, and writes Power BI-ready CSV exports plus a JSON run summary with
real computed metrics. No real organisation, vendor or individual is represented.

Docker: `docker compose run pipeline` runs the same pipeline in a clean container.

## Repository map

| Area | Purpose |
|---|---|
| `python/ingestion/` | Synthetic data generation and bronze loading |
| `python/transformation/` | Silver conformance, data-quality scoring, gold star schema |
| `python/features/` | Risk factor scoring |
| `python/models/` | Deterministic risk classifier, control recommender, gap detectors, summarisers |
| `python/monitoring/` | Operational monitoring and portfolio KPI alerting |
| `python/governance/` | Access-control validation and audit-trail assembly |
| `sql/` and `dbt/` | Bronze/silver/gold SQL and a parallel dbt project |
| `governance/` | Data catalogue, lineage, privacy, access control, risk register, model card |
| `powerbi/` | Semantic model, DAX measures, dashboard spec, theme, reproducible screenshot renderer |
| `docs/` | Business case, architecture, data dictionary, metrics catalogue, presentation materials |
| `tests/` | Automated tests for the generator, classifier and governance logic |

## What the AI layer actually does

The risk classifier, control recommender, documentation-gap detector, review scheduler, model
card summariser, risk-signal text extractor, governance summary generator and policy compliance
checker are **deterministic, rule-based Python** — no external LLM call, fully reproducible.
The risk classifier is independently validated against 91 use cases with a prior human-reviewed
tier: **73.6% exact-tier agreement, 98.9% agreement within one tier** (real computed metrics —
see `artifacts/run_summary.json` and `governance/model_card.md`). Every output carries a
`requires_human_validation` field; that is treated as a genuine control in this project's own
framework, not a disclaimer.

## Key results from the current synthetic portfolio

| Metric | Value |
|---|---|
| AI systems / use cases | 55 / 263 |
| Risk tier mix | 19 Critical · 156 High · 83 Medium · 5 Low |
| Unmanaged (shadow) systems | 5, down from an estimated 19 baseline |
| Ownership assigned | 82.1% |
| Overdue or unscheduled reviews | 41.8% |
| Documentation complete | 51.3% (Critical tier: 15.8% — the portfolio's weakest, a genuine finding) |
| Open incidents | 22 (4 Critical, inside SLA) |
| Data-quality overall pass rate | 96.8% |

Full catalogue of every metric, its computation and its owner: `docs/metrics_catalogue.md`.

## Power BI dashboard

Eight pages — AI Portfolio Overview, Risk Classification, Control Gaps, Review Status, Data and
Vendor Exposure, Model Monitoring, Incidents and Exceptions, Executive Governance Summary. Each
page bakes in a colour-coded legend, labelled axes, a hover-tooltip callout, a cross-filter
highlight and a removable filter-chip row.

![AI Portfolio Overview](powerbi/Screenshots/01_ai_portfolio_overview.png)

All 8 screenshots: [`powerbi/Screenshots`](powerbi/Screenshots) · annotated walkthroughs with
numbered callouts: [`powerbi/Mockups`](powerbi/Mockups) · semantic model:
[`powerbi/semantic_model.md`](powerbi/semantic_model.md) · DAX measures:
[`powerbi/dax_measures.md`](powerbi/dax_measures.md) · full spec:
[`powerbi/dashboard_specification.md`](powerbi/dashboard_specification.md).

## Documentation

Business: [`docs/business_case.md`](docs/business_case.md) ·
[`docs/operating_model.md`](docs/operating_model.md) ·
[`docs/executive_presentation.md`](docs/executive_presentation.md) ·
[`docs/portfolio_summary.md`](docs/portfolio_summary.md)

Technical: [`docs/architecture.md`](docs/architecture.md) ·
[`docs/data_dictionary.md`](docs/data_dictionary.md) ·
[`docs/metrics_catalogue.md`](docs/metrics_catalogue.md)

Governance: [`governance/data_catalogue.md`](governance/data_catalogue.md) ·
[`governance/lineage.md`](governance/lineage.md) ·
[`governance/privacy_assessment.md`](governance/privacy_assessment.md) ·
[`governance/access_control_matrix.md`](governance/access_control_matrix.md) ·
[`governance/risk_register.md`](governance/risk_register.md) ·
[`governance/model_card.md`](governance/model_card.md)

Interview prep: [`docs/five_minute_walkthrough.md`](docs/five_minute_walkthrough.md) ·
[`docs/technical_interview_guide.md`](docs/technical_interview_guide.md) ·
[`docs/business_interview_guide.md`](docs/business_interview_guide.md)

## Scaling to production

Swap the synthetic generator for real source-system extracts landed by Data Factory into a
Fabric Lakehouse bronze zone; point `dbt/profiles.yml` at a Fabric Warehouse target instead of
local DuckDB — the SQL in `dbt/models/` is written to move with minimal change. The Python
governance-assist logic has no DuckDB-specific dependency and runs equally well as a Fabric
notebook or scheduled job. Use `--dev-mode` (40 use cases) for fast local iteration and the
default (260 use cases) for anything resembling the packaged screenshots.
