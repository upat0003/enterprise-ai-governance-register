# Access Control Matrix

Role-based access to the governance register itself, and the control expectation the register
enforces on access to the AI systems and datasets it tracks.

## Register access (this application)

| Role | View use cases | Edit use case metadata | Approve (any stage) | Approve (AI Governance Board) | Close incidents | Manage control library / policy config |
|---|---|---|---|---|---|---|
| AI Governance Office (admin) | Yes | Yes | Yes | Yes | Yes | Yes |
| Business Unit Owner | Own BU only | Own BU only | Business Sponsor stage only | No | No | No |
| Data Protection Officer | Yes | No | Data Protection stage only | No | No | No |
| Security domain lead | Yes | No | Security stage only | No | Yes (security incidents) | No |
| AI Governance Board member | Yes | No | AI Governance Board stage only | Yes | No | No |
| Vendor Risk Management | Vendor-linked use cases | No | No | No | No | Vendor risk fields only |
| Auditor / read-only reviewer | Yes | No | No | No | No | No |
| Data Steward | Datasets they own | Dataset metadata only | No | No | No | No |

## Control expectation on the underlying AI systems and data

This is not a literal system permission list (that lives in each source system's own IAM) —
it is the control the register expects to see evidence of, checked by
`python/governance/access_control_checker.py`:

| Data classification | Minimum access control expected | Verified by |
|---|---|---|
| Public | None beyond standard corporate access | — |
| Internal | Role-based access, logged | `CTL-18` |
| Confidential | Role-based access + encryption at rest/in transit | `CTL-04`, `CTL-18` |
| Restricted (incl. special category) | Role-based access + encryption + named approver for write/train access | `CTL-04`, `CTL-18`, `CTL-03` |

## Segregation of duties

- The person who implements a control cannot also be its sole approver at the AI Governance
  Board stage — `approvals.approver_id` and `control_assessments.assessed_by` are independent
  fields and are expected to differ for Critical-tier use cases.
- Vendor risk assessments are performed by Vendor Risk Management, not by the business unit
  that procured the vendor product.

## Current computed exposure

`powerbi/data/access_control_exceptions.csv` lists every use case with write/train access to a
Confidential or Restricted dataset that is missing `CTL-04` or `CTL-18`; 40.7% of the 86
sensitive access pairs identified in this cycle are compliant. This matrix, not the computed
figure, is the control — the figure is what the matrix is being used to measure and improve.
