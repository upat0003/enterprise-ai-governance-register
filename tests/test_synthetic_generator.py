
from python.ingestion.generate_synthetic_data import generate_register


def test_generator_produces_linked_unique_records():
    data = generate_register(120, seed=7)
    assert data["ai_use_cases"].use_case_id.is_unique
    assert data["ai_systems"].system_id.is_unique
    assert data["business_units"].business_unit_id.is_unique


def test_generator_referential_integrity_is_mostly_valid():
    data = generate_register(150, seed=7)
    valid_systems = set(data["ai_systems"].system_id)
    assert data["ai_use_cases"].system_id.isin(valid_systems).mean() > 0.99
    valid_use_cases = set(data["ai_use_cases"].use_case_id)
    assert data["control_assessments"].use_case_id.isin(valid_use_cases).mean() > 0.99


def test_generator_contains_expected_quality_conditions():
    data = generate_register(200, seed=7)
    # ownership gap exists but is not total
    owner_missing_rate = data["ai_use_cases"].owner_id.isna().mean()
    assert 0.02 < owner_missing_rate < 0.5
    # status values carry raw casing/whitespace noise before silver conformance
    raw_statuses = set(data["ai_use_cases"].use_case_status.unique())
    assert len(raw_statuses) > 5
    # incidents include the deliberate "closed without a close date" defect
    closed = data["incidents"][data["incidents"].incident_status == "Closed"]
    assert closed.closed_date.isna().sum() > 0


def test_shadow_systems_are_present_and_mostly_unowned():
    data = generate_register(200, seed=7)
    shadow_systems = data["ai_systems"][data["ai_systems"].status.str.contains("Shadow", case=False)]
    assert len(shadow_systems) >= 1
    shadow_use_cases = data["ai_use_cases"][data["ai_use_cases"].system_id.isin(shadow_systems.system_id)]
    assert shadow_use_cases.owner_id.isna().mean() > 0.5


def test_control_library_covers_all_tiers():
    data = generate_register(120, seed=7)
    tiers = {"Low", "Medium", "High", "Critical"}
    covered = set()
    for tiers_str in data["control_library"].applicable_tiers:
        covered.update(tiers_str.split(";"))
    assert tiers.issubset(covered)
