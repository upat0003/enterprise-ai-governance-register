-- Silver layer: standardise free-typed status casing/whitespace and flag
-- referential-integrity defects without dropping rows, so stewardship can
-- act on them. Mirrors python/transformation/build_silver.py, expressed as
-- SQL for the parts of the estate that would run on Fabric Warehouse / dbt.
create or replace table silver.ai_use_cases as
select
    u.use_case_id,
    u.use_case_name,
    u.system_id,
    u.business_unit_id,
    u.owner_id,
    u.description,
    u.decision_supported,
    u.decision_autonomy,
    u.stakeholder_impact,
    u.data_sensitivity,
    u.deployment_scale,
    u.explainability,
    u.vendor_dependency,
    u.genai_flag,
    try_cast(u.go_live_date as date) as go_live_date,
    initcap(trim(lower(u.use_case_status))) as use_case_status,
    u.risk_tier_manual,
    try_cast(u.last_assessment_date as date) as last_assessment_date,
    (u.business_unit_id in (select business_unit_id from bronze.business_units)) as business_unit_valid,
    (u.owner_id is not null and u.owner_id in (select owner_id from bronze.owners)) as owner_present,
    (u.system_id in (select system_id from bronze.ai_systems)) as system_valid
from bronze.ai_use_cases u;

create or replace table silver.ai_systems as
select
    system_id, system_name, system_type, vendor_id, business_unit_id, hosting, foundation_model_family,
    try_cast(first_deployed_date as date) as first_deployed_date,
    case when trim(lower(status)) like 'shadow%' then 'Shadow / Unmanaged' else initcap(trim(lower(status))) end as status
from bronze.ai_systems;
