# Star Schema — DataPulse 360 (Gold)

Currency: EUR. Event times: UTC. Display: Europe/Brussels.

## Dimensions

| Dimension | Grain | Business key | Notes |
|-----------|-------|--------------|-------|
| dim_application | 1 row / application | application_id | Links to all facts |
| dim_department | 1 row / department | department_id | From applications |
| dim_supplier | 1 row / supplier | supplier_id | |
| dim_license_type | 1 row / subscription_type | subscription_type | |
| dim_incident_category | 1 row / category | incident_category | |
| dim_date | planned | date_key | Calendar role-playing; generate in Databricks SQL next |
| dim_asset | planned | asset_id | For AI4I equipment mapping |

## Facts

| Fact | Grain | Keys | Measure caution |
|------|-------|------|-----------------|
| fact_incidents | incident_id | application_id | Do not sum MTTR without averaging |
| fact_license_usage | assignment_id | application_id | Capacity is separate (purchased_seats) |
| fact_application_cost | application_id / year | application_id | annual_cost_eur |
| fact_application_monitoring | application_id + observed_at | application_id | Average availability |
| fact_security_events | risk_id | application_id | Filter by severity |
| fact_contracts | contract_id | application_id, supplier_id | Renewal windows |
| fact_maintenance_predictions | asset_id + model_version | asset_id | AI4I benchmark only |

## Filter directions (Power BI)

- Dimensions filter facts (1→*).
- Do not relate license capacity purchased seats directly to assignment rows without a bridge — use Gold `license_utilization` for utilization rate to avoid double counting.
