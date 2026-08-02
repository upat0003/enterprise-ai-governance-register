-- Vendor concentration and risk exposure: how many High/Critical use cases
-- sit behind each vendor, and whether that vendor's risk assessment is
-- current — the query behind the "Data and Vendor Exposure" page.
select
    v.vendor_name, v.vendor_type,
    count(distinct d.use_case_id) as use_cases,
    sum(case when d.risk_tier_auto in ('High', 'Critical') then 1 else 0 end) as high_or_critical_use_cases,
    max(vra.assessment_date) as last_vendor_assessment,
    max(vra.next_assessment_due) as next_vendor_assessment_due
from gold.dim_use_case d
join gold.dim_system s using (system_id)
join gold.dim_vendor v on v.vendor_id = s.vendor_id
left join gold.fact_vendor_risk_assessment vra on vra.vendor_id = v.vendor_id
group by 1, 2
order by high_or_critical_use_cases desc;
