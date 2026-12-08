# DAX measure definitions (to implement in Power BI Desktop)

These formulas are the target semantic model measures. Validate against Gold SQL/Python before marking Objective 7 done.

```dax
Total Applications = DISTINCTCOUNT ( dim_application[application_id] )

Total Annual Application Cost =
SUM ( fact_application_cost[annual_cost_eur] )

Purchased Licenses =
SUM ( license_utilization[purchased_seats] )

Assigned Licenses =
SUM ( license_utilization[assigned_licenses] )

Active Licenses =
SUM ( license_utilization[active_licenses] )

Inactive License Candidates =
SUM ( license_utilization[inactive_candidates] )

License Utilization Rate =
DIVIDE ( [Assigned Licenses], [Purchased Licenses] )

Potential Annual License Savings =
SUM ( license_utilization[potential_annual_savings_eur] )
-- Conditional; not guaranteed.

Total Incidents = COUNTROWS ( fact_incidents )

Resolved Incidents =
CALCULATE ( COUNTROWS ( fact_incidents ), fact_incidents[status] = "resolved" )

Open Incidents =
CALCULATE ( COUNTROWS ( fact_incidents ), fact_incidents[status] = "open" )

MTTR =
AVERAGE ( incident_performance[mttr_hours] )

SLA Compliance Rate =
AVERAGE ( sla_performance[sla_compliance_rate] )

Critical Security Risks =
CALCULATE (
    SUM ( cybersecurity_risk_summary[risk_count] ),
    cybersecurity_risk_summary[severity] = "critical"
)

Upcoming Contract Renewals =
COUNTROWS ( upcoming_contract_renewals )

Model Flagged Equipment =
CALCULATE (
    COUNTROWS ( equipment_failure_predictions ),
    equipment_failure_predictions[review_priority] = "high"
)
```

Import Gold CSV exports from `data/gold/*/`. Prefer Databricks connector when workspace access is available; otherwise document file refresh — never claim live connection for exports.
