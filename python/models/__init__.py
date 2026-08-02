"""Deterministic, rule-based governance-assist logic.

Every module in this package is plain, auditable Python: weighted scoring,
keyword matching, lookup tables and template strings. None of it calls an
external language model and none of it is probabilistic beyond the synthetic
data generation upstream — the same inputs always produce the same outputs,
which is a deliberate design choice for an assurance/compliance workload.

DISCLAIMER — every classification, recommendation, gap finding or generated
summary produced here is decision support only. It is not a substitute for
review by an accountable governance analyst, and it must not be quoted in a
regulatory, audit or board submission without human sign-off. Treat the
`requires_human_validation` field present on every output frame as a control,
not decoration.
"""
HUMAN_VALIDATION_NOTICE = (
    "Deterministic rule-based output. Requires review and sign-off by an accountable "
    "governance analyst before use in any regulatory, audit or board submission."
)
