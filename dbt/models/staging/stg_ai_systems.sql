select
    cast(system_id as varchar) as system_id, system_name, system_type, vendor_id, business_unit_id,
    hosting, foundation_model_family,
    try_cast(first_deployed_date as date) as first_deployed_date,
    case when trim(lower(status)) like 'shadow%' then 'Shadow / Unmanaged' else initcap(trim(lower(status))) end as status
from {{ source('raw', 'ai_systems') }}
