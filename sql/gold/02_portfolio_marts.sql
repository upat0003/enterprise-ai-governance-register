-- Portfolio-level marts consumed by the Executive Governance Summary page.
create or replace table gold.mart_risk_by_business_unit as
select bu.business_unit_name, d.risk_tier_auto, count(*) as use_cases
from gold.dim_use_case d
join gold.dim_business_unit bu using (business_unit_id)
group by 1, 2;

create or replace table gold.mart_control_gap_by_tier as
select ca.control_id, c.category, d.risk_tier_auto,
       round(100.0 * avg(case when ca.assessment_status = 'Implemented' then 1 else 0 end), 1) as implemented_pct
from gold.fact_control_assessment ca
join gold.dim_use_case d using (use_case_id)
join gold.dim_control c using (control_id)
group by 1, 2, 3;

create or replace table gold.mart_overdue_reviews_by_owner as
select o.owner_name, count(*) as overdue_use_cases
from gold.fact_review_schedule r
join gold.dim_use_case d using (use_case_id)
join gold.dim_owner o on o.owner_id = d.owner_id
where r.next_review_date < current_date or r.next_review_date is null
group by 1
order by 2 desc;
