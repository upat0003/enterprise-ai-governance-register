# Power BI Dashboard Specification

Eight pages, each answering one governance question. Every page shares: a persistent
filter-chip row (Period, Business Unit, Risk Tier — removable pills, top-right, replacing a
static "as of" date label), four KPI cards with movement colour and threshold context, a
primary decision visual with a colour-coded legend and labelled axes, a hover tooltip on one
highlighted data point per chart, a cross-filter highlight on the selected mark, a secondary
supporting visual, and a "What this means" narrative panel. This interaction contract is baked
into the reproducible screenshot renderer (`powerbi/Templates/render_mockups.py`) so every
mockup demonstrates it, not just describes it.

## 1. AI Portfolio Overview
**Question**: What does our AI estate actually look like? **Visuals**: use cases by business
unit (bar), cumulative use cases registered over time (line), risk tier mix (secondary bar).
**KPIs**: Total AI systems, Total use cases, Business units covered, Inventory coverage %.

## 2. Risk Classification
**Question**: Where is risk concentrated, and how good is the automated rating? **Visuals**:
risk-factor score heatmap by category, risk tier mix (donut), classifier agreement by tier
(secondary bar). **KPIs**: Critical use cases, High use cases, Classifier agreement rate,
Within-one-tier rate.

## 3. Control Gaps
**Question**: What controls are missing, and where should we act first? **Visuals**: control
category completion heatmap by risk tier, gap severity mix (donut), top control categories with
open recommendations (secondary bar). **KPIs**: Documentation complete %, Control gap rate,
Fully compliant %, Immediate-priority recommendations (count).

## 4. Review Status
**Question**: Which use cases need a human decision now? **Visuals**: prioritised review queue
(table, risk tier → days overdue), overdue reviews by owner (secondary bar). **KPIs**: Overdue
rate, Critically overdue count, Unscheduled count, Reviews due within 14 days.

## 5. Data and Vendor Exposure
**Question**: What data and third parties sit behind our AI estate? **Visuals**: dataset
classification × access-type heatmap, vendor type mix (donut), high/critical use cases per
vendor (secondary bar). **KPIs**: Sensitive access pairs, Access control compliant rate,
Vendor-backed use cases, Vendors overdue for reassessment.

## 6. Model Monitoring
**Question**: Are systems in production behaving as expected? **Visuals**: accuracy and drift
trend for a representative system, systems by monitoring status (secondary bar). **KPIs**:
Systems in Critical status, Average drift PSI, Average availability %, Average override rate.

## 7. Incidents and Exceptions
**Question**: Are AI-related incidents and control exceptions under control? **Visuals**:
prioritised incident register (table, severity → SLA), incidents by category (secondary bar).
**KPIs**: Open incidents, Critical open incidents, SLA compliance rate, Active exceptions.

## 8. Executive Governance Summary
**Question**: Are we on track against the programme's own targets? **Visuals**: KPI trend
(baseline → current → target line), KPI scorecard by measure (secondary bar). **KPIs**:
Inventory coverage %, Ownership assigned %, Overdue rate, Unmanaged systems (count).

## Tooltip and drill-through design

Every chart's highlighted mark carries a dark tooltip bubble with a pointer/leader line back to
the exact data point (see `powerbi/semantic_model.md -> Drill-through design` for full
drill-through targets). Right-click drill-through is available from Risk Classification to a
Use Case Detail page, from Control Gaps to a Control Recommendation Detail page, from Review
Status to a Review History page, and from Incidents and Exceptions to an Incident Detail page.

## Alert thresholds

See `powerbi/dax_measures.md -> Alert thresholds encoded as measures`. Cards and KPI colours
switch amber at the warning threshold and brick-red at the critical threshold, using the
`Risk Tier Colour` / `Review Status Colour` measure pattern.

## Mobile layout

Review Status and Model Monitoring are the two pages a Business Unit Owner or system owner is
most likely to check on a phone between meetings. Both are laid out as a single KPI column
followed by one primary visual, so they reflow cleanly into the Power BI mobile phone layout
without needing a separate custom mobile canvas for the remaining six pages, which are
designed for desktop/tablet review during governance meetings.
