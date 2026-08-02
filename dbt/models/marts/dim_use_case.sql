select
    u.*, f.decision_autonomy_score + f.stakeholder_impact_score + f.data_sensitivity_score
        + f.deployment_scale_score + f.explainability_score + f.vendor_dependency_score as composite_score
from {{ ref('stg_use_cases') }} u
join {{ ref('int_use_case_risk_features') }} f using (use_case_id)
