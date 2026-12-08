# Requirements Traceability Matrix — DataPulse 360

Source of truth: master development prompt (chat), `docs/objective-tracker.md`, `docs/product-requirements.md`, `ROADMAP.md`.  
Deadline: **12 January 2027 23:59 Europe/Brussels**. Target: **≥10/12** objectives; mandatory core **1–7 and 11**.

Status: `done` | `partial` | `missing` | `blocked`

| ID | Business objective | Priority | Status | Source files | Tests | Evidence | Dependencies | Outstanding problems | Acceptance criteria |
|----|--------------------|----------|--------|--------------|-------|----------|--------------|----------------------|---------------------|
| OBJ-01 | Public repo, README, CI, publishing automation | Mandatory | partial | README, `.github/workflows/ci.yml`, private `~\.datapulse-publisher` | CI runs | Public repo CI green; publisher dry-run + Task Scheduler | gh auth | Topics/Dependabot/PR template/branch protection incomplete; main behind develop | Public repo under takkamdarios; CI green; publisher respects Brussels windows |
| OBJ-02 | Kaggle/public data + synthetic enterprise data | Mandatory | partial | `data/generators`, `docs/dataset-registry.md`, `data/raw/ai4i` | `test_generators.py` | Synthetic samples; AI4I UCI zip SHA256 recorded | — | Kaggle CLI auth missing for IT tickets; UNSW not acquired | ≥1 genuine public dataset + reproducible synthetic; registry complete |
| OBJ-03 | Bronze/Silver/Gold pipeline tested | Mandatory | partial | `data/pipelines/bronze_ingest.py`, `databricks/**` | `test_bronze_ingest.py` | Local Bronze parquet | OBJ-02 | Silver/Gold incomplete; not PySpark/Delta yet | B/S/G implemented, idempotent, tested |
| OBJ-04 | Actual Databricks workspace run | Mandatory | blocked | — | — | — | Databricks Free Edition login | No workspace auth/evidence | Sanitized real run evidence for B/S/G |
| OBJ-05 | DQ, lineage, star schema | Mandatory | partial | `docs/data-lineage.md` | — | Lineage draft only | OBJ-03 | No star schema tables/docs verified | DQ checks + star dims/facts documented & tested |
| OBJ-06 | Genuine Power BI Exec + App Owner | Mandatory | missing | `powerbi/**` placeholders | — | — | OBJ-03/05 Gold export | No PBIP/DAX/Desktop validation | Reports open in Power BI Desktop |
| OBJ-07 | DAX validated + IT ops analytics | Mandatory | missing | `docs/metric-definitions.md` | — | Definitions only | OBJ-06 | No DAX files or SQL cross-checks | Measures validated vs SQL/Python |
| OBJ-08 | Predictive maintenance ML + MLflow | Optional | missing | `data/raw/ai4i`, `machine-learning/` | — | AI4I available locally | OBJ-02 | Model not trained | Trained/evaluated model; metrics stored; Gold predictions |
| OBJ-09 | Portfolio UI + Figma | Optional | missing | `frontend/README.md`, FastAPI portfolio | API tests | API only | — | No Next.js app; no Figma | Working UI + verified Figma |
| OBJ-10 | AI Analyst + custom MCP | Optional | missing | `mcp-server/README.md` | — | — | Gold/API | No MCP tools implemented | 8 tools, auth, audits, structured responses |
| OBJ-11 | Docker + local K8s running | Mandatory | partial | `docker-compose.yml`, `backend/Dockerfile` | — | Compose file exists | Docker Desktop; kind/k3d | Compose not smoke-verified; no K8s | Both running with health checks |
| OBJ-12 | Terraform validate + security/docs/evidence | Optional | missing | `infrastructure/terraform/` empty | — | — | Terraform CLI | CLI not installed | fmt/validate pass; scans; evidence pack |
| NFR-SEC | AuthN/Z, secrets, RBAC, audit | High | missing | `.env.example`, SECURITY.md | — | Placeholders only | — | No JWT/RBAC on API | Auth + RBAC + no secrets in Git |
| NFR-INT | AgentSphere/CyberShield adapters | Medium | missing | — | — | — | — | Not started | Versioned mock adapters |
| NFR-UI | Light navy/teal design system | Medium | missing | — | — | — | OBJ-09 | No frontend | Matches design rules |
| NFR-PUB | Brussels publishing windows | High | partial | private publisher | dry-run | Task registered | — | PR/merge automation incomplete | No automated writes outside windows |

## Unrecoverable / external

- Exact Figma file contents (not in repo).
- Databricks workspace screenshots (auth pending).
- Power BI Desktop validated PBIX/PBIP (not created).
- Paid Azure apply outputs (explicitly out of scope until approved).
