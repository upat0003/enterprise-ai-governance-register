-- Prioritised review queue: overdue/critically-overdue use cases ranked by
-- risk tier then days overdue, the query behind the "Review Status" page's
-- action list.
select
    d.use_case_id, d.use_case_name, d.risk_tier_auto, o.owner_name,
    r.next_review_date, date_diff('day', r.next_review_date, current_date) as days_overdue
from gold.dim_use_case d
left join gold.fact_review_schedule r using (use_case_id)
left join gold.dim_owner o on o.owner_id = d.owner_id
where r.next_review_date < current_date or r.next_review_date is null
order by
    case d.risk_tier_auto when 'Critical' then 0 when 'High' then 1 when 'Medium' then 2 else 3 end,
    days_overdue desc nulls first;
