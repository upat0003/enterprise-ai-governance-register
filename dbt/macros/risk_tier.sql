{% macro risk_tier(score_column) %}
case
    when {{ score_column }} >= 70 then 'Critical'
    when {{ score_column }} >= 45 then 'High'
    when {{ score_column }} >= 20 then 'Medium'
    else 'Low'
end
{% endmacro %}
