# Objective Tracker — DataPulse 360

Deadline: **12 January 2027 23:59 Europe/Brussels**  
Target: **≥10/12** objectives, including all mandatory core (1–7, 11).

Status legend: `not_started` | `in_progress` | `blocked` | `done` (implemented + tested + evidenced)

| # | Objective | Mandatory | Status | Evidence | Blockers |
|---|-----------|-----------|--------|----------|----------|
| 1 | Public repository, README, CI, publishing automation | Yes | in_progress | Public repo; CI green on develop/main; private publisher dry-run + Task Scheduler `DataPulse360Publisher` registered; first push in Tue window | Close issue #1 after documenting uninstall/status commands in private README (done) |
| 2 | Genuine Kaggle data + reproducible synthetic data | Yes | in_progress | Synthetic seed=360 + AI4I UCI download (10k rows) + registry updated | Kaggle CLI auth still missing for IT tickets mirror; UCI used as licensed alternative |
| 3 | Bronze / Silver / Gold pipeline implemented & tested | Yes | not_started | — | — |
| 4 | Actual Databricks workspace execution verified | Yes | not_started | — | Free Edition workspace auth pending |
| 5 | Data quality, lineage, star schema verified | Yes | not_started | — | — |
| 6 | Genuine Power BI Executive + App Owner reports | Yes | not_started | — | Desktop GUI steps after Gold export |
| 7 | DAX validated + IT operations analytics | Yes | not_started | — | Depends on #6 |
| 8 | Predictive maintenance model trained & evaluated | No | not_started | — | AI4I download pending |
| 9 | Application portfolio UI + actual Figma design | No | not_started | — | Figma account/MCP pending |
| 10 | AI Data Analyst + custom MCP server | No | not_started | — | — |
| 11 | Docker + local Kubernetes both running & tested | Yes | not_started | — | kind/minikube/k3d not installed |
| 12 | Terraform validate, security checks, docs, evidence | No | not_started | — | Terraform CLI not installed |

**Score:** 0/12 complete (Objective 1 nearly closed pending checklist sign-off) · Mandatory core incomplete: 1–7, 11  
**Last updated:** 2026-12-08 19:39 Europe/Brussels
