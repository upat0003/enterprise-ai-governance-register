# Business Case — Enterprise AI Governance and Use-Case Register

## Executive problem statement

The organisation now runs predictive models, generative AI copilots, chatbots, vendor AI
products and automated decision systems across every business unit, but has no single place to
answer basic accountability questions: which AI systems exist, who owns them, what data and
decisions they touch, whether they have been assessed, and whether anyone is watching them once
live. This register was built because that gap is a governance failure waiting to become an
incident, a regulatory finding, or both — and because "we don't actually know how many AI
systems we have" is not a defensible answer to a board, a regulator or a customer.

At the point this register was stood up, the organisation could locate roughly 61% of its AI
estate through informal channels. The rest — 5 systems and 27 linked use cases at this
assessment cycle — surfaced only through a targeted procurement and expense-log sweep, entering
the register as **Shadow / Unmanaged**: no assigned owner, no completed assessment, no
scheduled review.

## Stakeholder personas

| Persona | What they need from this register |
|---|---|
| **Chief Risk Officer / AI Governance Board** | A single source of truth for portfolio risk exposure, a defensible approval trail for Critical-tier systems, and confidence there is no material unmanaged AI use. |
| **Business Unit Owner** (e.g. Head of Retail Banking) | To know which AI systems their unit runs, who is accountable for each, and what is overdue for their sign-off. |
| **Data Protection Officer** | Which use cases touch personal or special-category data, and whether the required privacy control is in place before scale-up. |
| **AI Governance Analyst** (day-to-day user) | A prioritised, risk-ranked worklist instead of a spreadsheet reconciliation exercise before every audit or board pack. |
| **Vendor Risk Management** | Which vendors sit behind how many High/Critical use cases, and whether their security assessment is current. |
| **Model/System Owner** | Their system's monitoring health, open incidents, and next review date, without chasing five separate teams. |
| **Internal Audit** | An evidenced, timestamped approval and control-assessment trail per use case. |

## Current-state pain points

1. No inventory coverage guarantee — systems enter production through vendor procurement,
   embedded SaaS features and personal copilot subscriptions with no governance checkpoint.
2. Assessment preparation for a single use case took an estimated 18 hours of manual evidence
   collection across disconnected spreadsheets, emails and ticketing systems (baseline).
3. High-risk use cases were identified reactively — typically after an incident, complaint or
   audit finding — averaging 34 days from go-live to first risk assessment.
4. Ownership was inconsistently recorded; roughly a quarter of use cases had no clearly
   accountable individual.
5. Reviews lapsed silently — no automated reminder existed, so a use case's risk profile could
   drift for months between assessments.
6. Control gaps were invisible in aggregate — an individual reviewer might know their own use
   case's gaps, but no one could see the portfolio-wide pattern (e.g. that Critical-tier use
   cases systematically had the *worst* documentation completion, which this register's first
   run confirmed: 15.8% vs 51.3% portfolio average).

## Target-state operating model

See `docs/operating_model.md` for the full RACI and cadence. In outline: every new AI use case
is registered before go-live, is automatically risk-classified, receives its control and
approval requirements from the same rule set every time, is monitored on a cadence proportional
to its risk tier, and generates its own reminder when a review or reassessment falls due — with
every automated output explicitly flagged as requiring human sign-off before being relied upon.

## Baseline and target KPIs

| KPI | Baseline | Target | Measured this cycle |
|---|---|---|---|
| Inventory coverage | 61% | 100% | 100% (once discovered, every system — including 5 shadow systems — is captured) |
| Assessment preparation time (avg hours per use case) | 18 | 9 (-50%) | Structural: recommended controls and gap lists are now generated, not assembled by hand |
| High-risk identification time (avg days from go-live) | 34 | 5 | Structural: risk tier is computed at registration, not after an incident |
| Ownership assigned | 74% | 100% | 82.1% |
| Overdue reviews | 37% | 8% | 41.8% (this cycle's snapshot — the pre-remediation baseline the register now makes visible and actionable) |
| Control gap rate (documentation incomplete) | 42% | 12% | 48.7% (i.e. 51.3% complete) |
| Unmanaged AI systems (count) | 19 | 2 | 5 |

The "measured this cycle" column is the synthetic portfolio's first-run snapshot — deliberately
messy, consistent with a real first assessment cycle, not retrofitted to match the target. The
value case below is the estimated benefit of closing the gap between baseline and target.

## Estimated financial and operational value

Assumptions are stated so they can be challenged and refined; nothing here is presented as
audited savings.

- **Assessment efficiency**: 260 use cases × 9 hours saved × a fully-loaded analyst rate of
  AUD 95/hour ≈ **AUD 222,300 per full assessment cycle** in reduced manual evidence-gathering
  effort, before accounting for repeat cycles as the portfolio grows.
- **Faster high-risk detection**: reducing identification time from 34 to 5 days shortens the
  window in which an unassessed high-risk system operates unmonitored by ~29 days per new
  use case — a materially smaller exposure window for the ~15–20 new use cases expected per
  year at current AI adoption rates.
- **Incident and rework avoidance**: this cycle's register surfaced 74 incidents, 4 of them
  Critical and currently open. Structured root-cause tracking (`incidents.root_cause`) shows
  "undocumented deployment" and "missing human review step" recurring across otherwise
  unrelated systems — both are directly addressable by closing the documentation and
  human-oversight gaps this register makes visible, at an estimated avoided-incident value of
  AUD 40,000–120,000 per prevented Critical incident (remediation, regulatory response and
  reputational cost, conservatively scoped).
- **Audit readiness**: a defensible, timestamped approval and control-assessment trail
  (`powerbi/data/audit_trail.csv`) removes the multi-week manual reconstruction exercise
  typically required ahead of an internal or external AI audit.

## Risks and limitations of this programme

- The risk classifier is a documented rule set, not a learned model — it is only as good as the
  policy weights behind it and the honesty of self-reported use-case attributes at intake. See
  `governance/model_card.md` for its measured 73.6% exact-tier agreement against a
  human-reviewed sample.
- A register is only as complete as the discovery process feeding it; shadow AI that has not
  yet surfaced through a procurement or expense sweep is, by definition, not yet visible here.
- Automated reminders reduce the *chance* of a lapsed review being missed; they do not replace
  the accountable reviewer's judgement.
- This release does not include automated purpose-drift detection (a use case starting to
  process data outside its declared scope) — flagged as a near-term roadmap item.

## Adoption plan

1. **Weeks 1–2**: Register all known AI systems and use cases; run the initial risk
   classification and control-gap pass (this is the state captured in this repository).
2. **Weeks 3–6**: Close Critical- and High-tier documentation gaps first, prioritised by
   `control_recommendations.csv`; assign owners to every unowned use case.
3. **Weeks 7–10**: Stand up the review-cadence and overdue-alert cycle as a standing governance
   meeting input; onboard Business Unit Owners to their filtered view of the Power BI report.
4. **Ongoing**: New use cases are registered before go-live as a mandatory intake gate;
   quarterly procurement/expense sweeps continue to surface shadow AI until the unmanaged-count
   target is sustained at or below 2.
