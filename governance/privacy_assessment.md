# Privacy Impact Assessment — AI Governance Register Programme

This assessment covers the register itself (an internal governance tool operating on metadata
about AI systems, not on the personal data those systems process) and states the privacy
control expectation the register enforces on every use case it tracks.

## 1. What personal data does the register hold?

The register holds **metadata about AI use cases**, not the underlying personal data those use
cases process. Fields such as `owner_name`, `owner_email`, `approver_id` and `assessed_by`
identify enterprise staff acting in a professional capacity — comparable to entries in an asset
or risk register. No customer, employee or applicant personal data from the underlying AI
systems (e.g. bureau attributes, claims records, interview transcripts) is copied into this
register; the register records *that* a dataset containing such data exists and is classified,
not the data itself.

## 2. Personal data processed by the AI use cases the register tracks

`governance/data_catalogue.md` and `data/raw/datasets.csv` list 34 datasets; 26 are flagged
`contains_pii = true` and 5 additionally `contains_special_category = true` (health, biometric
or minors data). Every use case reading, writing, training on or scoring against one of these
datasets is visible in `powerbi/data/bridge_use_case_dataset.csv`, joined to its data
classification — this is how the **Data and Vendor Exposure** dashboard page answers "what
personal data does this AI system touch" without a manual survey.

## 3. Lawful basis and purpose limitation

Purpose limitation is enforced structurally: `use_case_datasets.access_type` records whether a
use case reads, writes, trains on or scores against a dataset, and `CTL-14` (data minimisation
reviewed) is a required control for Medium tier and above. A use case accessing a dataset
outside its declared purpose is a finding for the next assessment cycle, not something the
register infers automatically — automated purpose-drift detection is out of scope for this
release and is listed in `docs/business_case.md` limitations.

## 4. Special category and minors data

Special-category datasets (health, biometric, minors) trigger the highest documentation bar:
`CTL-05` (fairness assessment) and `CTL-03` (privacy assessment) are both required for any
Critical-tier use case, and the free-text override-keyword rule in
`configs/governance_policy.yml` forces a Critical classification for any use case whose
description references biometric identification, social scoring or covert manipulation,
regardless of its computed score.

## 5. Data subject rights

Access, correction and deletion requests against the underlying AI systems' data are handled by
the system-of-record process for each dataset (owned by the listed `data_steward_id`), not by
this register. The register's role is to make it possible to answer "which AI systems process
this person's data" in support of such a request — a capability enabled by the
`use_case_datasets` bridge but not yet automated into a subject-access workflow.

## 6. Computed exposure at this assessment cycle

From the current pipeline run (`artifacts/run_summary.json`):

- 86 use-case/dataset pairs involve write or train access to a Confidential or Restricted
  dataset (`python/governance/access_control_checker.py`).
- 40.7% of those pairs have both required access-control controls (`CTL-04`, `CTL-18`)
  Implemented; the remainder are logged in `powerbi/data/access_control_exceptions.csv` as a
  standing remediation list, not silently accepted.

## 7. Residual risk and recommendation

Residual privacy risk is concentrated in vendor-hosted generative AI systems processing
Restricted data (interview transcripts, call recordings) without a completed vendor risk
assessment on file — see `governance/risk_register.md` items R-04 and R-07. Recommendation:
prioritise `CTL-03` and `CTL-09` closure for these systems in the next assessment cycle before
expanding their deployment scale.

**Requires human validation** — this assessment reflects the current computed state of the
register and is a starting point for the Data Protection Officer's review, not a substitute
for it.
