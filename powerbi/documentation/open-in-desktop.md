# Open DataPulse Power BI project (manual GUI — exact steps)

Power BI Desktop is present on this machine (Store app). PBIP project path:

`powerbi/reports/DataPulse360/DataPulse360.pbip`

## Exact actions only you can click

1. Ensure Gold CSVs exist: `python -m data.pipelines.run_medallion --with-ml`
2. Open **Power BI Desktop**.
3. File → Open → browse to `DataPulse360.pbip`.
4. If prompted about unsaved/unsupported preview features, enable **Power BI Project** format.
5. For each table partition path, confirm relative CSV paths resolve (or Get Data → Text/CSV from `data/gold/**`).
6. Model view: create relationships  
   - `dim_application[application_id] 1—* license_utilization[application_id]`  
   - `dim_application[application_id] 1—* fact_incidents[application_id]`  
   - `dim_application[application_id] 1—* application_cost_summary[application_id]`
7. Paste measures from `powerbi/dax/measures.tmdl` / `powerbi/dax/measures.md`.
8. Build pages: Executive Overview, Application Owner (priority).
9. File → Save. Export a sanitized screenshot to `docs/screenshots/powerbi-executive.png`.

Connection mode for this project: **file import from Gold CSV** (not live Databricks) until workspace SQL warehouse is authorized.

## RLS (roles)

Create roles `executive_viewer`, `application_owner`, `ciso` with filters aligned to API RBAC (`department_id` for owners). Test View as role.
