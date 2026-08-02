"""Check that write/train access to sensitive datasets carries the required security control.

Any use case that writes to or trains on a Confidential or Restricted dataset is
expected to have an Implemented `CTL-04` (security assessment) and `CTL-18`
(access control matrix current) record. This module computes the exceptions —
it does not maintain the access control matrix itself, which is a governed
document (`governance/access_control_matrix.md`) reviewed by the Security
domain, not generated data.
"""
from __future__ import annotations

import pandas as pd

SENSITIVE_CLASSES = {"Confidential", "Restricted"}
HIGH_RISK_ACCESS = {"Write", "Train"}
REQUIRED_CONTROLS = {"CTL-04", "CTL-18"}


def check(use_case_datasets: pd.DataFrame, datasets: pd.DataFrame, control_assessments: pd.DataFrame) -> pd.DataFrame:
    joined = use_case_datasets.merge(datasets[["dataset_id", "dataset_name", "data_classification"]], on="dataset_id", how="left")
    sensitive_access = joined[joined.data_classification.isin(SENSITIVE_CLASSES) & joined.access_type.isin(HIGH_RISK_ACCESS)]

    implemented = control_assessments[control_assessments.assessment_status.eq("Implemented")]
    implemented_by_uc = implemented.groupby("use_case_id").control_id.apply(set).to_dict()

    rows = []
    for r in sensitive_access.itertuples():
        have = implemented_by_uc.get(r.use_case_id, set())
        missing = sorted(REQUIRED_CONTROLS - have)
        rows.append({
            "use_case_id": r.use_case_id, "dataset_id": r.dataset_id, "dataset_name": r.dataset_name,
            "data_classification": r.data_classification, "access_type": r.access_type,
            "missing_access_controls": "; ".join(missing) if missing else None,
            "access_control_compliant": len(missing) == 0,
        })
    return pd.DataFrame(rows).drop_duplicates(subset=["use_case_id", "dataset_id", "access_type"])


def summary(checked: pd.DataFrame) -> dict:
    if checked.empty:
        return {"sensitive_access_pairs": 0, "compliant_pct": 100.0}
    return {
        "sensitive_access_pairs": len(checked),
        "compliant_pct": round(float(checked.access_control_compliant.mean() * 100), 1),
        "non_compliant_use_cases": sorted(checked[~checked.access_control_compliant].use_case_id.unique().tolist()),
    }
