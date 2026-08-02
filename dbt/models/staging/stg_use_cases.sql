select
    cast(use_case_id as varchar) as use_case_id,
    cast(use_case_name as varchar) as use_case_name,
    cast(system_id as varchar) as system_id,
    cast(business_unit_id as varchar) as business_unit_id,
    owner_id, description, decision_supported, decision_autonomy, stakeholder_impact,
    data_sensitivity, deployment_scale, explainability, vendor_dependency,
    cast(genai_flag as boolean) as genai_flag,
    try_cast(go_live_date as date) as go_live_date,
    initcap(trim(lower(use_case_status))) as use_case_status,
    risk_tier_manual
from {{ source('raw', 'ai_use_cases') }}
