-- Fails if an Active use case has no owner assigned — ownership is required
-- for anything other than a Shadow/Unmanaged discovery record.
select use_case_id from {{ ref('stg_use_cases') }}
where owner_id is null and use_case_status = 'Active'
