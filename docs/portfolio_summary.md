# Portfolio Summary

## One-paragraph summary

Built an end-to-end enterprise AI governance and use-case register — a medallion-architecture
data platform (DuckDB/Fabric-aligned bronze-silver-gold, dbt models, Python pipeline) covering
263 synthetic AI use cases across 55 systems and 10 business units. Designed and validated a
deterministic, rule-based risk classifier (73.6% exact agreement, 98.9% within-one-tier
agreement against a human-reviewed sample), a control-gap and documentation-completeness
engine, an automated overdue-review alerting system, and an 8-page Power BI governance report
with a full semantic model and DAX measure catalogue. Delivered with governance artefacts
(data catalogue, lineage, privacy assessment, access control matrix, risk register, model
card), automated tests, CI/CD and Docker packaging.

## Resume-ready bullet points

- Designed and built a medallion-architecture (bronze/silver/gold) AI governance data platform
  on DuckDB and Python, ingesting 18 linked entities (AI systems, use cases, vendors, controls,
  incidents, monitoring) with realistic data-quality defects, and orchestrated via a single
  reproducible pipeline entrypoint.
- Developed a deterministic, weighted risk-classification engine for 263 AI use cases against a
  documented six-factor policy, and independently validated it against a human-reviewed sample
  (73.6% exact agreement, 98.9% agreement within one risk tier, full confusion matrix and
  per-tier precision/recall).
- Built rule-based governance-assist logic — control recommendation, documentation-gap
  detection, overdue-review scheduling, policy compliance scoring and templated model-card
  summarisation — with an explicit human-validation control on every generated output.
- Authored a full AI governance framework: control library (20 controls), risk taxonomy,
  approval workflow, data catalogue, lineage documentation, privacy and access-control
  assessments, and an incident/exception register, surfacing that Critical-tier use cases had
  the lowest documentation completion in the portfolio (15.8% vs 51.3% average).
- Designed and shipped an 8-page Power BI governance report (semantic model, star schema, DAX
  measure catalogue, drill-through and tooltip design) with a reproducible Python/Pillow
  screenshot-rendering pipeline for portfolio and stakeholder review.
- Implemented automated testing, GitHub Actions CI/CD, Docker packaging and configuration-driven
  policy management (YAML) so the entire platform — data, models, dashboards — regenerates from
  a single command.

## Skills demonstrated

Python (pandas, scikit-learn conventions, DuckDB), SQL, dbt, data modelling (star schema,
medallion architecture), rule-based/deterministic AI system design and evaluation, data
governance and responsible AI controls, Power BI (semantic modelling, DAX, dashboard design),
CI/CD, Docker, technical writing for executive, business and technical audiences.

## Suggested elevator pitch (verbal)

"I built a governance register that gives an enterprise one place to see every AI system it
runs, automatically risk-rate it against a documented policy, and see exactly what control or
paperwork gap needs closing before an auditor finds it first — and I validated the automated
risk-rating against real human judgement rather than just asserting it works."
