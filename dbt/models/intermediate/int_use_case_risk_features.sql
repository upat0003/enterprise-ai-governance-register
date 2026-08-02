-- Numeric risk sub-scores, mirroring configs/governance_policy.yml and
-- python/features/risk_features.py so the weighting logic is expressed the
-- same way whether it runs in the Python pipeline or a dbt-orchestrated
-- Fabric warehouse job.
select
    use_case_id,
    case decision_autonomy
        when 'Human-in-the-loop' then 0 when 'Human-on-the-loop' then 10 when 'Fully automated' then 20 end as decision_autonomy_score,
    case stakeholder_impact
        when 'Internal only' then 0 when 'Employees' then 9 when 'Consumers' then 17
        when 'Vulnerable individuals or safety/legal/financial/health outcomes' then 25 end as stakeholder_impact_score,
    case data_sensitivity
        when 'None or public' then 0 when 'Internal business data' then 7 when 'Personal information' then 14
        when 'Special category / biometric / health / minors' then 20 end as data_sensitivity_score,
    case deployment_scale
        when 'Pilot (<100 users)' then 0 when 'Department (100-1000 users)' then 6
        when 'Enterprise-wide (1000-10000 users)' then 10 when 'External / mass-market (>10000 users)' then 15 end as deployment_scale_score,
    case explainability
        when 'Fully interpretable (rules or scorecard)' then 0 when 'Interpretable ML with explainability tooling' then 4
        when 'Complex ML without explainability tooling' then 8 when 'Opaque / generative / foundation model' then 12 end as explainability_score,
    case vendor_dependency
        when 'In-house built' then 0 when 'Vendor-configured on owned data' then 3
        when 'Vendor black-box / SaaS AI' then 6 when 'Embedded copilot outside org control' then 8 end as vendor_dependency_score
from {{ ref('stg_use_cases') }}
