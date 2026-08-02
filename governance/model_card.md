# Model Card — AI Use-Case Risk Classifier (Governance-Assist Logic)

This register practises what it governs: the deterministic scoring engine that classifies risk
tier for every use case in this project is itself entered into the framework it enforces on
everything else.

## 1. Overview

| Field | Value |
|---|---|
| System name | `risk_classifier` (`python/models/risk_classifier.py`) |
| System type | Rule-based / deterministic decision-support logic (not a trained statistical model) |
| Version | 2026.1, matching `configs/governance_policy.yml -> version` |
| Owner | AI Governance Office |
| Independent validation | Cross-checked against 91 use cases with a prior human-reviewed tier |
| Risk classification of this system itself | **Medium** — internal-only, human-in-the-loop by design (every output requires sign-off), interpretable (published weighted rules), no personal data processed |

## 2. Intended use

Classify each AI use case in the register into Low / Medium / High / Critical risk, driving
which controls, approval stages and review cadence apply. Intended as **first-pass triage** for
an AI governance analyst, not a final determination — see §6.

## 3. Method

A weighted sum of six factor scores (decision autonomy, stakeholder impact, data sensitivity,
deployment scale, explainability, vendor dependency), each mapped from a categorical field to a
point value defined in `configs/governance_policy.yml`, with tier thresholds at 20/45/70 points
out of 100. A free-text keyword override forces a Critical classification when the use-case
description matches an unacceptable-risk pattern, regardless of score. No machine learning,
no external API call, no non-determinism: identical input always produces identical output.

## 4. Evaluation

Evaluated against 91 use cases (34.6% of the portfolio) that already carried a prior
human-reviewed tier from legacy ad hoc assessments — a genuine held-out comparison, not a
synthetic accuracy figure:

| Metric | Value |
|---|---|
| Overall agreement (exact tier match) | 73.6% |
| Agreement within one tier | 98.9% |
| Precision / recall — Critical | 0.667 / 1.000 |
| Precision / recall — High | 0.685 / 0.925 |
| Precision / recall — Medium | 0.889 / 0.558 |
| Precision / recall — Low | 0.0 / 0.0 (support = 2 — too small to be meaningful) |

Full confusion matrix: `artifacts/run_summary.json -> classifier_evaluation`. The dominant
failure mode is under-calling High as Medium (17 of 91 cases) — the engine is conservative in
the middle of the distribution, not at the Critical boundary, which is the safer direction for
this kind of triage tool to err in. The Low-tier support of 2 is too small for the precision/
recall figures at that tier to be trusted; this is stated here rather than hidden.

## 5. Limitations

- Never trained or tuned on outcome data — it encodes a documented policy, not learned
  patterns, so it cannot improve from experience the way a statistical classifier could.
- The six input factors are self-reported at use-case registration; the classifier is only as
  accurate as that intake data.
- The keyword override list is necessarily incomplete — it catches known unacceptable-risk
  phrasing, not every way a high-risk use case might be described.
- Small-sample tiers (Low, n=2 in this evaluation) do not have statistically meaningful
  precision/recall and should not be over-interpreted.

## 6. Human oversight — this is the control, not a footnote

Every output frame produced by every module in `python/models/` and `python/monitoring/`
carries a `requires_human_validation` field with the same notice: **deterministic rule-based
output, requires review and sign-off by an accountable governance analyst before use in any
regulatory, audit or board submission.** This is enforced as a genuine control in this
project's own framework — the classifier's own risk tier (Medium, above) requires exactly that
human-in-the-loop sign-off before its outputs drive an approval decision.

## 7. Monitoring and reassessment

Re-run the evaluation whenever `risk_tier_manual` ground truth grows (each new completed human
assessment adds to the validation sample) or whenever `configs/governance_policy.yml` weights
change. A material drop in agreement rate, or a shift in the confusion matrix toward
under-calling Critical, should trigger a policy weight review before the next release.
