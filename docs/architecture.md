# Architecture — DataPulse 360

## Business context

EuroTrans Group (fictional) operates ~3,000 employees, ~150 applications, and thousands of licenses/contracts/assets. Fragmented operational, financial, incident, and security data blocks decisions. DataPulse 360 consolidates trusted datasets for cost, license optimization, SLA, incidents, renewals, security trends, and maintenance risk.

## Logical architecture

```mermaid
flowchart LR
  subgraph Sources
    Kaggle[Kaggle / UCI public]
    Synth[Synthetic generators]
    Mock[Mock AgentSphere / CyberShield]
  end

  subgraph Lakehouse
    Bronze[Bronze Delta]
    Silver[Silver Delta]
    Gold[Gold Delta + KPIs]
  end

  subgraph Serving
    API[FastAPI]
    MCP[Custom MCP server]
    PBI[Power BI Desktop]
    Web[Next.js portfolio]
  end

  Sources --> Bronze --> Silver --> Gold
  Gold --> API
  Gold --> MCP
  Gold --> PBI
  API --> Web
  MCP --> Analyst[AI Data Analyst]
```

## Medallion + star schema

- **Bronze:** raw ingest with source, batch, ingestion timestamp, file, version, status.
- **Silver:** typed, deduplicated, referential checks, quarantine for rejects.
- **Gold:** KPI tables and star schema facts/dims for BI and MCP tools.

Star dimensions: `dim_date`, `dim_application`, `dim_department`, `dim_supplier`, `dim_license_type`, `dim_incident_category`, `dim_asset`.  
Facts: incidents, license usage, application cost, monitoring, security events, contracts, maintenance predictions.

## Runtime vs coding models

Cursor Auto is the coding assistant. Application runtime LLMs use a configurable provider abstraction (`mock` | `xai` | `openai_compatible` | `ollama`) with budgets/timeouts. Cursor subscription does not imply external API credits.

## Deployment

- Containerize: API, frontend, MCP.
- Do not containerize: Power BI Desktop, managed Databricks.
- Local Kubernetes (kind/k3d/minikube) for Objective 11.
- Terraform Azure reference modules: validate only until apply is approved.
