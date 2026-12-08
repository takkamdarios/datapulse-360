# ROADMAP — DataPulse 360

Deadline: **12 January 2027 23:59 Europe/Brussels**

## Schedule

| Window | Focus | Objectives |
|--------|-------|------------|
| 8–13 Dec 2026 | Environment, repository, publisher, dataset registry, synthetic data | 1, 2 |
| 14–20 Dec 2026 | Medallion pipelines, data quality, actual Databricks run | 3, 4, 5 (start) |
| 21–27 Dec 2026 | Star schema, DAX, genuine Power BI reports | 5, 6, 7 |
| 28 Dec–3 Jan 2027 | Web portfolio, APIs, predictive maintenance ML | 8, 9 (start) |
| 4–9 Jan 2027 | AI analyst, MCP, Docker, local Kubernetes, Terraform | 9, 10, 11, 12 |
| 10–12 Jan 2027 | E2E validation, Power BI verification, screenshots, evidence | All gaps |

## Principles

- Prefer mandatory core (1–7, 11) over optional polish.
- Databricks and Power BI cannot be substituted with mocks for completion.
- Document blockers honestly; continue unaffected work when optional services are blocked.
- Publish only inside permitted local windows via private scheduler.

## Milestones

1. **M0 — Bootstrap** (this week): public repo, docs, synthetic data, CI skeleton, publisher.
2. **M1 — Lakehouse:** Bronze→Silver→Gold + Databricks evidence.
3. **M2 — BI:** Star schema, PBIP/DAX, Executive + Application Owner reports.
4. **M3 — Product:** Portfolio UI, ML pipeline, MCP analyst.
5. **M4 — Ops:** Docker + local K8s running, Terraform validate, portfolio evidence pack.
