# TASKS — DataPulse 360

## Next step (resume here)

1. **You:** `kaggle auth login` then `.\scripts\download_kaggle_dataset.ps1` (OBJ-2).
2. **You:** Databricks Free Edition + `databricks auth login --host https://<workspace>` (OBJ-4). See `docs/databricks-setup.md`.
3. **You:** Open `powerbi/reports/DataPulse360/DataPulse360.pbip` in Power BI Desktop; finish visuals; save screenshot (OBJ-6). Exact clicks in `powerbi/documentation/open-in-desktop.md`.
4. Continue AI Analyst LLM wiring (mock works; real Grok needs API key).
5. Expand frontend pages (contracts, security, AI analyst, admin) + Figma import.

## Verified this session

- [x] Star schema dims including `dim_date` / `dim_asset`; license join regression tests
- [x] JWT + RBAC on API; Docker health + authenticated KPIs on `:8360`
- [x] Next.js app on `:3360` with login/executive/portfolio/licenses/incidents/pipelines
- [x] Playwright screenshots under `docs/screenshots/`
- [x] kind cluster `datapulse` deployed; pod Ready; health via port-forward `:8361`
- [x] Terraform installed; `fmt` + `init -backend=false` + `validate` succeeded
- [x] Databricks notebooks 01–03 prepared (execution blocked on auth)
- [x] PBIP/TMDL project scaffolded (Desktop open still required)
- [x] 11 pytest tests passing

## One-time auth blockers (do not repeat)

| Need | Exact action |
|------|----------------|
| Kaggle | `kaggle auth login` OR `%USERPROFILE%\.kaggle\kaggle.json` |
| Databricks | Free Edition workspace + modern CLI `databricks auth login --host …` |
| Power BI GUI | Open PBIP and complete visuals (Desktop installed) |
