# Five-Minute Walkthrough Script

Use this to demo the project live — in an interview, a stakeholder session, or a recorded
screen-share. Timings are approximate for a five-minute slot.

## 0:00–0:45 — The problem in one breath
"This organisation runs AI everywhere — predictive models, copilots, chatbots, vendor products
— but couldn't answer which ones exist, who owns them, or whether anyone's watching them. I
built a governance register that answers that, end to end, on synthetic data with the same
mess a real first assessment cycle would have: missing owners, inconsistent status values,
incidents closed without a close date."

## 0:45–1:30 — Show the AI Portfolio Overview page
"263 use cases across 55 systems and 10 business units. Notice the risk distribution isn't
evenly spread — 19 Critical, 156 High. And this filter-chip row lets me drop into just Retail
Banking or just vendor-hosted systems."

## 1:30–2:15 — Show Risk Classification
"Every use case gets a risk tier from six weighted factors — decision autonomy, stakeholder
impact, data sensitivity, deployment scale, explainability, vendor dependency — all documented
in one YAML policy file, not a black box. I validated it: 73.6% exact agreement against 91
use cases that already had a human-reviewed tier, 98.9% agreement within one tier. That
evaluation, with its confusion matrix, is a real computed result, not a placeholder number."

## 2:15–3:00 — Show Control Gaps
"This is the page that surprised me most building it: Critical-tier use cases have the *worst*
documentation completion rate in the portfolio — 15.8% versus 51.3% overall. That's a genuine,
counter-intuitive finding the data produced, and it's exactly the kind of thing a governance
register should surface before an auditor does."

## 3:00–3:35 — Show Review Status
"41.8% of use cases are overdue or unscheduled for review right now. The register computes
this automatically from a tiered review cadence — 90 days for Critical, down to 730 for Low —
and raises an alert; it doesn't wait for someone to notice."

## 3:35–4:15 — Show Model Monitoring and Incidents and Exceptions
"For systems in production, I generate weekly accuracy, drift, availability and latency
metrics and score them against documented thresholds — a couple of systems are trending toward
a drift warning here. And 74 incidents are tracked with severity, SLA and root cause; four
Critical incidents are open right now."

## 4:15–4:45 — The one thing I want to land
"Every single output from the rule-based classification and recommendation logic is tagged
`requires_human_validation`. I treat that as a control, not a caveat — it's in the model card
for the classifier itself, because the classifier is entered into its own governance framework.
Nothing here calls an external AI service; it's deterministic, auditable Python, which matters
a lot for something that's meant to support regulatory and audit conversations."

## 4:45–5:00 — Close
"Everything you just saw — the data, the pipeline, the dashboards — regenerates from one
command: `python -m python.run_pipeline`. Happy to walk through the risk-scoring code or the
Power BI semantic model next, whichever's more useful."
