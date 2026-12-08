# Data Lineage — DataPulse 360

## Current (bootstrap)

```text
data/generators/generate.py
  → data/samples/*.csv + manifest.json
    → FastAPI portfolio services (read-only)
```

Provenance field: `synthetic-eurotrans-fictional` on every generated row.
Seed: `360` (configurable).

## Planned lakehouse lineage

```text
Sources (Kaggle/UCI/synthetic/mock APIs)
  → Bronze Delta (raw + ingest metadata)
    → Silver Delta (validated / quarantine)
      → Gold KPI tables + star schema
        → Power BI / API / MCP
```

Pipeline execution records (planned): execution_id, status, start/end, processed, rejected, errors, last_success, retries.

Do not fabricate successful Databricks runs — evidence will be attached under `docs/screenshots/` after real execution.
