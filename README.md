# DataPulse 360

[![CI](https://github.com/takkamdarios/datapulse-360/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/takkamdarios/datapulse-360/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Enterprise intelligence platform for **EuroTrans Group** (fictional): consolidate application cost, license utilization, incidents/SLA, contracts, security risk and predictive maintenance into trusted datasets, **genuine Power BI**, Databricks lakehouse processing, and an AI analyst grounded in custom MCP tools.

## Business problem

Fragmented operational and financial data across ~150 applications blocks CIO/CFO/CDO, application owners, procurement, ops and CISO decisions. DataPulse 360 delivers **verified metrics** — AI explains, it does not invent figures.

## Target users

Application Owners, CIO, CFO, CDO, data engineers/analysts, IT service managers, procurement, operations/maintenance, CISO, executives.

## Implementation status (honest)

| Area | Status |
|------|--------|
| Public repo + CI + private publisher | Working |
| Synthetic enterprise data (seed 360) | Working |
| AI4I public dataset (UCI) | Downloaded locally (gitignored raw) |
| Local Bronze → Silver → Gold + star exports | Working (pandas/parquet precursor) |
| FastAPI + JWT/RBAC | Working (`:8360`) |
| Next.js web app | Working (`:3360`) — login, executive, portfolio, licenses, incidents |
| Custom MCP analytical tools | Implemented (token auth) |
| AI4I model trained/evaluated | Working; Gold predictions integrated |
| kind Kubernetes deploy | Working (`kind-datapulse`, health via `:8361`) |
| Terraform validate | Working (`terraform validate` success) |
| Screenshots | [docs/screenshots/](docs/screenshots/) |
| **Kaggle CLI download** | **Blocked** — run `kaggle auth login` once |
| **Actual Databricks workspace run** | **Blocked** — see `docs/databricks-setup.md` |
| **Power BI Desktop verification** | **PBIP ready** — open in Desktop (`powerbi/documentation/open-in-desktop.md`) |
| Figma | Design tokens/wireframes pending verified Figma file |

![Login](docs/screenshots/web-login.png)

![Executive](docs/screenshots/web-executive.png)

Progress tracker: [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) · [docs/objective-tracker.md](docs/objective-tracker.md) · [docs/ports.md](docs/ports.md)

## Architecture

```mermaid
flowchart LR
  Sources[Kaggle/UCI + Synthetic] --> Bronze --> Silver --> Gold
  Gold --> API[FastAPI :8360]
  Gold --> MCP[MCP tools]
  Gold --> PBI[Power BI Desktop]
  API --> Web[Next.js planned]
  ML[AI4I sklearn] --> Gold
```

Details: [docs/architecture.md](docs/architecture.md) · Star schema: [docs/star-schema.md](docs/star-schema.md)

## Stack

Databricks (Spark/Delta/SQL) · Power BI Desktop (DAX/PBIP) · scikit-learn · FastAPI · Next.js (planned) · Docker · Kubernetes (planned) · Terraform (planned) · custom MCP · configurable LLM providers (`mock` default)

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
python -m data.generators.generate --seed 360 --output data/samples
python -m data.pipelines.run_medallion
pytest -q
uvicorn backend.app.main:app --port 8360
```

### Docker

```powershell
docker compose up -d --build api
curl http://127.0.0.1:8360/health
```

See [docs/deployment/docker.md](docs/deployment/docker.md).

### MCP tools

```powershell
$env:GOLD_DIR="data/gold"; $env:MCP_API_TOKEN="local-dev-token-change-me"
uvicorn mcp-server.src.server:APP --app-dir . --port 8100
# GET /tools/get_executive_kpis with header X-API-Token
```

## Data attribution

- Synthetic EuroTrans data: fictional (`provenance=synthetic-eurotrans-fictional`).
- AI4I 2020: UCI DOI [10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C) — **synthetic industrial benchmark, not safety-critical**.
- Registry: [docs/dataset-registry.md](docs/dataset-registry.md)

## Security

See [SECURITY.md](SECURITY.md). No secrets in Git. MCP/API analytical tools are read-only and token-gated.

## Demo (3 minutes)

1. Show architecture + objective tracker honesty about Databricks/Power BI gaps.
2. `curl` management path: health → portfolio → license optimization candidates.
3. Show Gold `management_kpis` and AI4I metrics JSON under `machine-learning/artifacts/`.

## License

MIT — [LICENSE](LICENSE)
