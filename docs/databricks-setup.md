# Databricks Free Edition — one authentication action required

CLI on this machine is the **legacy** `databricks` 0.18.x. Prefer the current Databricks CLI for Free Edition auth.

## Exact manual step (once)

1. Create/open a Databricks Free Edition workspace: https://docs.databricks.com/aws/en/getting-started/free-edition  
2. In PowerShell (user-level):
   ```powershell
   winget install Databricks.DatabricksCLI
   databricks auth login --host https://<your-workspace-host>
   ```
3. Reply in chat with **only** the workspace host URL (no tokens). Then the agent will upload samples, run `databricks/notebooks/01–03`, validate Gold tables, and capture sanitized screenshots.

## Notebooks prepared

- `databricks/notebooks/01_bronze_ingest.py`
- `databricks/notebooks/02_silver_transform.py`
- `databricks/notebooks/03_gold_build.py`
- `databricks/sql/management_kpis.sql`

Until auth succeeds, Objective 4 remains **blocked** (local medallion is not a substitute).
