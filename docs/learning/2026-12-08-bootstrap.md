# Learning note — Bootstrap (2026-12-08)

## What we set up

- **GitHub public repo** hosts versioned source; `develop` for active work, `main` for stable merges.
- **Synthetic generators** create reproducible CSV fixtures with a fixed NumPy seed so pipelines and tests stay deterministic.
- **FastAPI** exposes read-only portfolio endpoints over those fixtures before the lakehouse is ready.
- **Dataset registry** tracks license, provenance, and limitations — required before claiming Kaggle usage.

## Why

Without seeded fixtures, BI/API/MCP work cannot proceed while Databricks auth and Kaggle downloads are pending. Generators unblock a vertical slice without inventing “live” enterprise data.

## Where in code

- Generators: `data/generators/generate.py`
- API: `backend/app/main.py`, `backend/app/api/portfolio.py`, `backend/app/services/portfolio.py`
- Tests: `tests/unit/test_generators.py`, `tests/unit/test_api_health.py`

## How components communicate

Generator writes CSV → portfolio service reads CSV → HTTP JSON to clients. Later, Gold Delta tables replace CSV paths behind the same service interfaces.

## Test / troubleshoot

```bash
pip install -r backend/requirements.txt
python -m data.generators.generate --seed 360 --output data/samples
pytest -q
```

If API returns empty lists, confirm `data/samples/applications.csv` exists and `SAMPLE_OUTPUT_DIR` points at it.

## Alternatives

- Fabric/Synapse instead of Databricks — rejected: Databricks is a mandatory objective.
- Pure React charts instead of Power BI — rejected for BI objectives.

## Interview prompts

1. Why separate license **capacity** from **assignments**?
2. How does a fixed seed help Medallion testing?
3. What must an MCP tool return besides numbers?

## Exercise

Add a generator table `application_dependencies` (from_app, to_app, dependency_type) with seed 360 and a unit test asserting determinism.
