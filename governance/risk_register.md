# AI Governance Risk Register

Risks to the enterprise from AI use (not risks to this software project — see
`docs/business_case.md` §Risks and Limitations for delivery risk). Ratings are Low / Medium /
High / Critical, consistent with the use-case risk tiers elsewhere in the register.

| ID | Risk | Likelihood | Impact | Rating | Owner | Mitigation | Status |
|---|---|---|---|---|---|---|---|
| R-01 | Shadow/unmanaged AI systems process business data outside any control framework | High | High | Critical | AI Governance Office | Quarterly procurement and expense-log sweep; this register now tracks 5 discovered shadow systems | Open — remediation in progress |
| R-02 | Critical-tier use cases have the lowest documentation completion rate in the portfolio (15.8% vs 51.3% overall) | High | Critical | Critical | AI Governance Office | Prioritise Critical-tier control closure in `control_recommendations.csv` before scale-up | Open |
| R-03 | Automated decision systems in Retail Banking and Insurance operate with "Fully automated" autonomy on financial outcomes | Medium | High | High | Divisional AI Risk Committee | Confirm human-override path (`CTL-07`) is implemented and tested for every fully-automated, customer-facing use case | Open |
| R-04 | Vendor-hosted generative AI systems processing Restricted data without a current vendor risk assessment | Medium | High | High | Vendor Risk Management | 2 of 14 vendors have never been assessed; schedule within the quarter | Open |
| R-05 | Ownership gap — 17.9% of use cases have no assigned owner, concentrated in shadow systems | Medium | Medium | Medium | AI Governance Office | Ownership assignment is now a registration-blocking field for new intake | Open |
| R-06 | Employment-impacting automated decisions (resume screening, attrition prediction) without a documented fairness assessment | Medium | High | High | Responsible AI function | `CTL-05` recommended for all High/Critical HR use cases; track closure in Control Gaps page | Open |
| R-07 | Generative AI copilots and chatbots classified with "opaque" explainability and no reason-code capability | High | Medium | High | Responsible AI function | Explainability tooling assessment for all vendor-hosted generative systems above Pilot scale | Open |
| R-08 | Overdue and unscheduled reviews (41.8% of the portfolio) delay detection of control decay | High | Medium | High | AI Governance Office | Automated overdue-review alerting now live (`governance_alerts.csv`); escalate Critically overdue items weekly | Open |
| R-09 | Incident root causes recur (undocumented deployment, missing human review step) across otherwise unrelated systems | Medium | Medium | Medium | AI Governance Office | Root-cause taxonomy tracked in `incidents.root_cause`; review quarterly for systemic themes | Monitoring |
| R-10 | Deterministic governance-assist outputs (risk tier, gap findings) are trusted without human review | Low | High | Medium | AI Governance Office | Every generated output carries a `requires_human_validation` field and this is a standing control (see `governance/model_card.md`) | Mitigated by design |

## Risk appetite statement

The organisation accepts Low and Medium risk-tier AI use cases with standard business-unit
governance. High-tier use cases require Divisional AI Risk Committee approval and cannot go
live without a completed privacy and security assessment. Critical-tier use cases require AI
Governance Board approval and are reviewed every 90 days; any use case matching a prohibited-
pattern keyword (social scoring, biometric identification for surveillance, covert
manipulation) is escalated regardless of its computed score and is not, in the current policy,
something the organisation is prepared to deploy without board-level sign-off and a documented
alternative-analysis.
