# Learning note — Audit + Medallion + AI4I (2026-12-08)

## Technologies

- **Medallion (Bronze/Silver/Gold):** progressive refinement of data quality; Bronze keeps raw+metadata, Silver validates, Gold serves analytics.
- **Star schema:** dimensions filter facts; avoid joining purchased capacity to every assignment row when computing spend.
- **AI4I:** public synthetic maintenance set; failure-mode columns must be excluded from features to prevent leakage.
- **MCP-style tools:** authenticated, parameterized reads over Gold — never free-form SQL from the LLM.

## Where in code

- Pipelines: `data/pipelines/{bronze_ingest,silver_transform,gold_build,run_medallion}.py`
- ML: `machine-learning/src/train_ai4i.py`
- MCP: `mcp-server/src/server.py`
- Audit: `docs/audit/PROJECT_AUDIT.md`, `docs/requirements-traceability.md`

## Test

```powershell
pytest -q
python -m data.pipelines.run_medallion
python machine-learning/src/train_ai4i.py
```

## Interview prompts

1. Why can a local parquet medallion not close the Databricks objective?
2. How do you prevent double counting license costs?
3. What does “conditional savings” mean for executives?

## Exercise

Add `dim_date` generation (2024–2027) and link `fact_incidents.created_at` to `date_key`.
