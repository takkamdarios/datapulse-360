# Objective Tracker — DataPulse 360

Deadline: **12 January 2027 23:59 Europe/Brussels**  
Target: **≥10/12** objectives, including all mandatory core (1–7, 11).

Status legend: `not_started` | `in_progress` | `blocked` | `done` (implemented + tested + evidenced)

| # | Objective | Mandatory | Status | Evidence | Blockers |
|---|-----------|-----------|--------|----------|----------|
| 1 | Public repository, README, CI, publishing automation | Yes | in_progress | Public repo; CI python green; PR #14 merged; publisher task | GitGuardian flagged demo secrets; branch protection |
| 2 | Genuine Kaggle data + reproducible synthetic data | Yes | in_progress | Synthetic seed 360; UCI AI4I | **Kaggle auth** (`kaggle auth login`) |
| 3 | Bronze / Silver / Gold pipeline implemented & tested | Yes | in_progress | Local medallion + tests; Gold KPIs | Databricks Delta execution still required for full close with #4 |
| 4 | Actual Databricks workspace execution verified | Yes | blocked | Notebooks 01–03 ready | Free Edition auth |
| 5 | Data quality, lineage, star schema verified | Yes | in_progress | Silver quarantine; dim_date/dim_asset; FK/license tests | Databricks SQL lineage evidence |
| 6 | Genuine Power BI Executive + App Owner reports | Yes | in_progress | PBIP/TMDL + open-in-desktop steps | Desktop open/save + screenshots |
| 7 | DAX validated + IT operations analytics | Yes | in_progress | measures.tmdl + Python Gold cross-check matrix | Power BI measure result column |
| 8 | Predictive maintenance model trained & evaluated | No | in_progress | RF metrics; 10k Gold predictions | Richer MLflow UI evidence |
| 9 | Application portfolio UI + actual Figma design | No | in_progress | Next.js pages + screenshots | Figma file verification |
| 10 | AI Data Analyst + custom MCP server | No | in_progress | 8 MCP tools + auth | Real LLM provider + analyst UX |
| 11 | Docker + local Kubernetes both running & tested | Yes | done | Compose `:8360`; kind `datapulse` Ready; `:8361` health | — |
| 12 | Terraform validate, security checks, docs, evidence | No | in_progress | `terraform validate` success; modules; screenshots | Resolve GitGuardian on demo creds |

**Score:** **1/12** verified complete · Mandatory remaining: 1–7  
**Last updated:** 2026-12-08 20:50 Europe/Brussels
