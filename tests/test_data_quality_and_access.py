import pandas as pd

from python.governance.access_control_checker import check, summary
from python.transformation.build_silver import _clean_status


def test_clean_status_standardises_casing_and_whitespace():
    raw = pd.Series(["active", "ACTIVE ", " Active", "shadow / unmanaged", "Piloting"])
    cleaned = _clean_status(raw)
    assert set(cleaned) == {"Active", "Shadow / Unmanaged", "Piloting"}


def test_access_control_checker_flags_missing_controls_on_sensitive_write_access():
    use_case_datasets = pd.DataFrame([
        {"use_case_id": "UC-1", "dataset_id": "DS-1", "access_type": "Write"},
        {"use_case_id": "UC-2", "dataset_id": "DS-2", "access_type": "Read"},
    ])
    datasets = pd.DataFrame([
        {"dataset_id": "DS-1", "dataset_name": "Restricted data", "data_classification": "Restricted"},
        {"dataset_id": "DS-2", "dataset_name": "Public data", "data_classification": "Public"},
    ])
    control_assessments = pd.DataFrame(columns=["use_case_id", "control_id", "assessment_status"])
    checked = check(use_case_datasets, datasets, control_assessments)
    assert len(checked) == 1  # only the Restricted+Write pair is in scope
    assert checked.iloc[0].access_control_compliant == False
    result = summary(checked)
    assert result["sensitive_access_pairs"] == 1
    assert result["compliant_pct"] == 0.0


def test_access_control_checker_passes_when_controls_implemented():
    use_case_datasets = pd.DataFrame([{"use_case_id": "UC-1", "dataset_id": "DS-1", "access_type": "Train"}])
    datasets = pd.DataFrame([{"dataset_id": "DS-1", "dataset_name": "Confidential data", "data_classification": "Confidential"}])
    control_assessments = pd.DataFrame([
        {"use_case_id": "UC-1", "control_id": "CTL-04", "assessment_status": "Implemented"},
        {"use_case_id": "UC-1", "control_id": "CTL-18", "assessment_status": "Implemented"},
    ])
    checked = check(use_case_datasets, datasets, control_assessments)
    assert checked.iloc[0].access_control_compliant == True
