-- Databricks SQL validation queries (run after Gold notebook)
SELECT * FROM workspace.datapulse_gold.management_kpis;

SELECT
  application_id,
  purchased_seats,
  assigned_licenses,
  inactive_candidates,
  potential_annual_savings_eur
FROM workspace.datapulse_gold.license_utilization
ORDER BY potential_annual_savings_eur DESC
LIMIT 25;
