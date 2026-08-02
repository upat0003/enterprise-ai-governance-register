# DAX Measure Library

```DAX
Use Cases := DISTINCTCOUNT('Dim Use Case'[use_case_id])
Systems := DISTINCTCOUNT('Dim System'[system_id])
Critical Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[risk_tier_auto] = "Critical")
High Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[risk_tier_auto] = "High")
High Or Critical Use Cases := [Critical Use Cases] + [High Use Cases]
High Or Critical Rate := DIVIDE([High Or Critical Use Cases], [Use Cases])

Owned Use Cases := CALCULATE([Use Cases], NOT ISBLANK('Dim Use Case'[owner_id]))
Ownership Assigned Rate := DIVIDE([Owned Use Cases], [Use Cases])

Unmanaged Systems := CALCULATE([Systems], 'Dim System'[status] = "Shadow / Unmanaged")

Documentation Complete Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[documentation_complete] = TRUE())
Documentation Complete Rate := DIVIDE([Documentation Complete Use Cases], [Use Cases])
Control Gap Rate := 1 - [Documentation Complete Rate]

Fully Compliant Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[fully_compliant] = TRUE())
Fully Compliant Rate := DIVIDE([Fully Compliant Use Cases], [Use Cases])

Overdue Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[is_overdue] = TRUE())
Overdue Rate := DIVIDE([Overdue Use Cases], [Use Cases])
Critically Overdue Use Cases := CALCULATE([Use Cases], 'Dim Use Case'[review_urgency] = "Critically overdue")

Classifier Agreement Rate := 
    VAR Labelled = CALCULATETABLE('Dim Use Case', NOT ISBLANK('Dim Use Case'[risk_tier_manual]))
    VAR Matches = COUNTROWS(FILTER(Labelled, 'Dim Use Case'[risk_tier_manual] = 'Dim Use Case'[risk_tier_auto]))
    RETURN DIVIDE(Matches, COUNTROWS(Labelled))

Open Incidents := CALCULATE(COUNTROWS('Fact Incident'), 'Fact Incident'[incident_status] <> "Closed")
Critical Open Incidents := CALCULATE([Open Incidents], 'Fact Incident'[severity] = "Critical")
Incidents Closed Within SLA := 
    CALCULATE(COUNTROWS('Fact Incident'), 'Fact Incident'[incident_status] = "Closed",
        DATEDIFF('Fact Incident'[opened_date], 'Fact Incident'[closed_date], HOUR) <= 'Fact Incident'[sla_hours])
Incident SLA Compliance Rate := DIVIDE([Incidents Closed Within SLA], CALCULATE(COUNTROWS('Fact Incident'), 'Fact Incident'[incident_status] = "Closed"))

Sensitive Access Pairs := COUNTROWS('Access Control Exceptions')
Access Control Compliant Rate := CALCULATE(DIVIDE(COUNTROWS('Access Control Exceptions'), 
    COUNTROWS('Access Control Exceptions')), 'Access Control Exceptions'[access_control_compliant] = TRUE())

Vendor Backed Use Cases := CALCULATE([Use Cases], NOT ISBLANK('Dim System'[vendor_id]))
Vendor Concentration Rate := DIVIDE([Vendor Backed Use Cases], [Use Cases])

Average Accuracy := AVERAGE('Fact Monitoring'[accuracy])
Average Drift PSI := AVERAGE('Fact Monitoring'[prediction_drift_psi])
Systems In Critical Monitoring Status := CALCULATE(DISTINCTCOUNT('Fact Monitoring'[system_id]), 'Fact Monitoring'[overall_status] = "Critical")

DQ Pass Rate := AVERAGE('Data Quality Results'[pass_rate])
DQ Status := IF([DQ Pass Rate] < 0.95, "Attention needed", "Healthy")

Risk Tier Colour := SWITCH(SELECTEDVALUE('Dim Use Case'[risk_tier_auto]),
    "Critical", "#9E3B3A", "High", "#B8902F", "Medium", "#46587A", "Low", "#3F7D58", "#C9B8E3")

Review Status Colour := SWITCH(TRUE(),
    SELECTEDVALUE('Dim Use Case'[review_urgency]) = "Critically overdue", "#9E3B3A",
    SELECTEDVALUE('Dim Use Case'[review_urgency]) = "Overdue", "#B8902F",
    SELECTEDVALUE('Dim Use Case'[review_urgency]) = "Unscheduled", "#9E3B3A",
    "#3F7D58")

KPI Baseline := SELECTEDVALUE('KPI Scorecard'[baseline])
KPI Target := SELECTEDVALUE('KPI Scorecard'[target])
KPI Current := SELECTEDVALUE('KPI Scorecard'[current])
KPI On Target := SELECTEDVALUE('KPI Scorecard'[on_target])

Use Cases MoM Δ := [Use Cases] - CALCULATE([Use Cases], DATEADD('Dim Date'[Date], -1, MONTH))
Overdue Rate WoW Δ := [Overdue Rate] - CALCULATE([Overdue Rate], DATEADD('Dim Date'[Date], -1, WEEK))
Dynamic Title := SELECTEDVALUE('Dim Business Unit'[business_unit_name], "All business units") & " — " & SELECTEDVALUE('Dim Use Case'[risk_tier_auto], "All risk tiers")
```

## Alert thresholds encoded as measures

| Measure | Warning | Critical |
|---|---|---|
| Overdue Rate | > 20% | > 35% |
| Documentation Complete Rate | < 75% | < 60% |
| Classifier Agreement Rate | < 80% | < 65% |
| Average Drift PSI | ≥ 0.10 | ≥ 0.25 |
| Incident SLA Compliance Rate | < 97% | < 90% |
| Unmanaged Systems | > 2 | > 8 |
