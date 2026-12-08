# Objective Tracker — DataPulse 360

Deadline: **12 January 2027 23:59 Europe/Brussels**  
Target: **≥10/12** objectives, including all mandatory core (1–7, 11).

Status legend: `not_started` | `in_progress` | `blocked` | `done` (implemented + tested + evidenced)

| # | Objective | Mandatory | Status | Evidence | Blockers |
|---|-----------|-----------|--------|----------|----------|
| 1 | Public repository, README, CI, publishing automation | Yes | in_progress | Public repo; CI; publisher; PR template; Dependabot | Branch protection / issue #1 close pending |
| 2 | Genuine Kaggle data + reproducible synthetic data | Yes | in_progress | Synthetic + UCI AI4I | Kaggle IT tickets auth pending |
| 3 | Bronze / Silver / Gold pipeline implemented & tested | Yes | in_progress | Local medallion + tests; Gold CSV/parquet | Not yet PySpark/Delta on Databricks |
| 4 | Actual Databricks workspace execution verified | Yes | blocked | — | Free Edition auth |
| 5 | Data quality, lineage, star schema verified | Yes | in_progress | Silver quarantine + star-schema.md + Gold dims/facts | dim_date/dim_asset incomplete; Databricks SQL pending |
| 6 | Genuine Power BI Executive + App Owner reports | Yes | not_started | DAX draft + Gold exports | Desktop validation pending |
| 7 | DAX validated + IT operations analytics | Yes | not_started | measures.md | Depends on #6 |
| 8 | Predictive maintenance model trained & evaluated | No | in_progress | metrics JSON; Gold predictions | MLflow tracking thin; joblib local-only |
| 9 | Application portfolio UI + actual Figma design | No | not_started | API only | — |
| 10 | AI Data Analyst + custom MCP server | No | in_progress | 8 tools + auth tests | LLM analyst UX not built; AgentSphere wire pending |
| 11 | Docker + local Kubernetes both running & tested | Yes | in_progress | Docker `:8360` healthy | K8s tools missing |
| 12 | Terraform validate, security checks, docs, evidence | No | not_started | README stub | Terraform CLI missing |

**Score:** 0/12 fully verified · Mandatory core incomplete: 1–7, 11  
**Last updated:** 2026-12-08 20:05 Europe/Brussels
