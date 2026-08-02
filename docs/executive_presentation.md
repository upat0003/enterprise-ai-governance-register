# Executive Presentation — AI Governance and Use-Case Register

*A ten-slide narrative for an AI Governance Board or executive risk committee briefing.*

## Slide 1 — The question we couldn't answer
"How many AI systems do we have, and are any of them unmanaged?" Six months ago the honest
answer was "roughly 61% of them, we think." Today it's 100% — including 5 systems we found
because we went looking, not because they told us they existed.

## Slide 2 — What this register is
A single, risk-ranked inventory of every AI use case in the organisation — predictive models,
generative AI, copilots, chatbots, vendor products and automated decision systems — with
ownership, risk tier, control status, approval trail and review schedule all in one place.

## Slide 3 — How risk is classified
Six factors — decision autonomy, stakeholder impact, data sensitivity, deployment scale,
explainability, vendor dependency — scored against a documented, board-approved policy. No
black box: the weights are in `configs/governance_policy.yml`, not a model no one can inspect.

## Slide 4 — Where the risk actually sits
19 Critical, 156 High, 83 Medium, 5 Low across the current portfolio of 263 use cases. The
Critical tier is small by design — that's what "Critical" should mean — but it is also, right
now, the tier with the *worst* documentation completion (15.8% vs 51.3% portfolio average).
That is this quarter's number one action.

## Slide 5 — The shadow AI problem, quantified
5 systems and 27 linked use cases entered the register as Shadow/Unmanaged: no owner, no
assessment, discovered through procurement and expense-log review rather than the intake
process. Down from an estimated 19 at the start of this programme; target is 2.

## Slide 6 — What's overdue, right now
41.8% of use cases are overdue, critically overdue, or have never had a review scheduled.
That number is not a criticism of any one team — it is the reason this register exists: it was
previously invisible in aggregate.

## Slide 7 — What the register recommends, automatically
For every use case, the register recommends the specific controls it's missing against a
20-item control library, scaled to risk tier — 1,949 outstanding recommendations this cycle,
236 of them "Immediate" priority on Critical-tier use cases.

## Slide 8 — What we're not claiming
Every generated classification, recommendation and gap finding carries an explicit
"requires human validation" flag. This is decision support for a governance analyst, not an
autonomous compliance function — and that distinction is itself a control we track (see
`governance/model_card.md`).

## Slide 9 — The value case
Estimated AUD ~222,000 saved per assessment cycle in reduced manual evidence-gathering time,
a ~29-day reduction in time-to-detect for newly registered high-risk use cases, and a
defensible, timestamped audit trail replacing a multi-week manual reconstruction exercise
before the next AI audit. Full assumptions in `docs/business_case.md`.

## Slide 10 — What we're asking for
Sign-off to make use-case registration a mandatory pre-go-live gate, and a standing 30-minute
slot in the monthly risk committee agenda to work the Control Gaps and Review Status pages as
a live action list, not a static report.

---
*Speaker note: pair this with `docs/five_minute_walkthrough.md` for a live product
demonstration, and `powerbi/Screenshots/` for the report itself.*
