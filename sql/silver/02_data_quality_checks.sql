-- Illustrative SQL equivalents of governance/data_quality_rules.yml. The
-- Python pipeline (python/transformation/build_silver.py) is the executable
-- source of truth for powerbi/data/data_quality_results.csv; these queries
-- are what an analyst would run directly against the warehouse to
-- spot-check a single rule.
-- DQ-001: use_case_id unique and not null
select count(*) as violations
from (select use_case_id, count(*) c from silver.ai_use_cases group by 1 having c > 1 or use_case_id is null);

-- DQ-002: owner_id present
select round(100.0 * avg(case when owner_id is not null then 1 else 0 end), 1) as owner_present_pct
from silver.ai_use_cases;

-- DQ-005: control assessments reference a valid use case
select round(100.0 * avg(case when ca.use_case_id in (select use_case_id from silver.ai_use_cases) then 1 else 0 end), 1) as valid_fk_pct
from bronze.control_assessments ca;

-- DQ-008: incidents closed without a close date (defect the pipeline surfaces, not silently fixes)
select count(*) as closed_without_date
from bronze.incidents
where lower(incident_status) = 'closed' and (closed_date is null or closed_date = '');
