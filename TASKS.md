# TASKS — DataPulse 360

## Current focus

**Highest-priority incomplete mandatory work:** Objective 4 (Databricks execution) and Objective 6 (Power BI), after merging the medallion/MCP/Docker feature branch.

### Next step (resume here)

1. Merge `feature/medallion-gold-mcp-docker` → `develop` (then PR `develop` → `main` when stable).
2. User: complete Databricks Free Edition signup/login; agent will run Bronze/Silver/Gold job and capture sanitized screenshots.
3. Open Power BI Desktop; import Gold CSVs; implement DAX from `powerbi/dax/measures.md`; save PBIP.
4. Install `kind` (or k3d) + write/deploy K8s manifests for API/MCP.
5. Optional: add `%USERPROFILE%\.kaggle\kaggle.json` for IT tickets dataset.

### Done recently

- [x] Requirements traceability + project audit + status
- [x] Silver + Gold local pipelines + star schema doc
- [x] AI4I train/eval + Gold predictions
- [x] MCP tool server (8 tools, token auth)
- [x] Docker Compose smoke on port 8360
- [x] PR template, Dependabot, CI hardening

### Blockers

- Databricks Free Edition authentication (user)
- Kaggle credentials (optional enrichment)
- Terraform / kind / Helm not installed
- Keep Cursor model on **Auto**
