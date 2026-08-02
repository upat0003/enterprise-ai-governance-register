-- Gold star schema. dim_use_case is intentionally wide (risk tier, feature
-- scores, documentation and compliance status) because the Power BI report
-- filters and slices on it directly; true event-grain facts stay separate
-- and join back through use_case_id / system_id.
create or replace table gold.dim_business_unit as select * from silver.business_units;
create or replace table gold.dim_owner as select * from silver.owners;
create or replace table gold.dim_vendor as select * from silver.vendors;
create or replace table gold.dim_system as select * from silver.ai_systems;
create or replace table gold.dim_dataset as select * from silver.datasets;
create or replace table gold.dim_control as select * from silver.control_library;

create or replace table gold.dim_use_case as
select u.*, f.risk_tier_auto, f.composite_score_pct
from silver.ai_use_cases u
left join risk_classification f using (use_case_id);

create or replace table gold.fact_control_assessment as select * from silver.control_assessments;
create or replace table gold.fact_approval as select * from silver.approvals;
create or replace table gold.fact_review_schedule as select * from silver.review_schedule;
create or replace table gold.fact_incident as select * from silver.incidents;
create or replace table gold.fact_monitoring as select * from silver.monitoring_results;
create or replace table gold.fact_vendor_risk_assessment as select * from silver.vendor_risk_assessments;
create or replace table gold.bridge_use_case_dataset as select * from silver.use_case_datasets;
