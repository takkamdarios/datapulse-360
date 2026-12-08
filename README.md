# DataPulse 360

Enterprise intelligence platform for **EuroTrans Group** (fictional European company): consolidate application cost, license utilization, incidents/SLA, contracts, security risk, and predictive maintenance into trusted datasets, Power BI reports, and an AI-assisted analyst.

![DataPulse 360](docs/screenshots/.gitkeep)

> Screenshots of running Databricks, Power BI, and the web app will be linked here as Objectives 4–11 are evidenced.

## Business problem

Fragmented operational, financial, incident, and security data across ~150 applications and thousands of licenses blocks CIO/CFO/CDO, application owners, procurement, ops, and CISO decisions. DataPulse 360 delivers verified metrics — not invented AI figures.

## Users

Application Owners, CIO, CFO, CDO, data engineers/analysts, business analysts, IT service managers, procurement, operations/maintenance engineers, CISO, executives — with role-appropriate views and permissions.

## Features (current vs planned)

| Area | Status |
|------|--------|
| Synthetic enterprise data (fixed seed) | Implemented |
| Dataset registry | Draft (Kaggle download pending) |
| FastAPI portfolio read API | Implemented (seeded CSV) |
| Databricks Medallion Bronze/Silver/Gold | Planned |
| Power BI Executive + App Owner | Planned (genuine Desktop) |
| Predictive maintenance (AI4I) | Planned |
| Custom MCP AI analyst | Planned |
| Docker + local Kubernetes | Planned |

## Stack

Databricks (Spark/Delta/SQL), Power BI Desktop (DAX/PBIP), scikit-learn/MLflow, FastAPI, Next.js/React/TypeScript/Tailwind, Docker, local Kubernetes, Terraform (Azure reference), configurable LLM providers, custom MCP.

## Architecture

See [docs/architecture.md](docs/architecture.md).

```mermaid
flowchart LR
  Sources[Kaggle + Synthetic] --> Bronze --> Silver --> Gold
  Gold --> API[FastAPI]
  Gold --> PBI[Power BI]
  Gold --> MCP[MCP tools]
  API --> Web[Next.js]
```

## Quick start

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
python -m data.generators.generate --seed 360 --output data/samples
pytest -q
uvicorn backend.app.main:app --reload --port 8000
```

Health: `GET http://localhost:8000/health`  
Portfolio: `GET http://localhost:8000/api/v1/portfolio/applications`

Copy `.env.example` → `.env` for local overrides.

## Repository

- GitHub: https://github.com/takkamdarios/datapulse-360
- Branches: `main` (stable), `develop` (active work)
- Tracker: [docs/objective-tracker.md](docs/objective-tracker.md) · [TASKS.md](TASKS.md) · [ROADMAP.md](ROADMAP.md)

## Data attribution

Synthetic EuroTrans data is fictional. Public datasets (Kaggle IT tickets, AI4I, UNSW-NB15) are registered in [docs/dataset-registry.md](docs/dataset-registry.md) with licenses and limitations. AI4I is a **synthetic industrial benchmark**, not railway/safety-critical data.

## Security

See [SECURITY.md](SECURITY.md). No secrets in Git. MCP/API queries are parameterized and read-only.

## License

MIT — [LICENSE](LICENSE)

## Demo guide (3 minutes)

1. Generate samples and start the API (commands above).
2. Open `/health` and `/api/v1/portfolio/license-optimization-candidates`.
3. Explain Medallion → Power BI → MCP path using architecture diagram (lakehouse evidence added later).
