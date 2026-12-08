# TASKS — DataPulse 360

## Current focus (2026-12-08 → 2026-12-13)

**Highest-priority incomplete mandatory work:** finish Objective 1 evidence (CI + publisher) → Objective 2 (genuine Kaggle download).

### Next step (resume here)

1. Scaffold Bronze→Silver→Gold local pipeline (PySpark/Delta where practical) under `databricks/` + quality tests (Objective 3 / issue #3).
2. Databricks Free Edition: create/login workspace, document auth, run one real Bronze/Silver/Gold job and save sanitized evidence (Objective 4).
3. Optional: add `%USERPROFILE%\.kaggle\kaggle.json` and download IT Service Tickets for incident taxonomy enrichment (issue #2 remainder).
4. Keep Auto model selected; publish only via private publisher windows.

### Done this session

- [x] Public repo `takkamdarios/datapulse-360` (visibility PUBLIC)
- [x] `develop` branch, MIT license, `.gitignore`, `.env.example`
- [x] Repo layout + core docs + objective tracker
- [x] Fixed-seed synthetic generators + `data/samples` + registry draft
- [x] FastAPI health + portfolio endpoints + tests (3 passed)
- [x] GitHub Actions CI workflow
- [x] Private publisher at `%USERPROFILE%\.datapulse-publisher\` (outside Git)
- [x] AI4I downloaded from UCI into gitignored `data/raw/ai4i/`
- [x] Local Bronze ingest (`data/pipelines/bronze_ingest.py`) + test

### Blocked / needs manual action

- **Model picker:** Keep Cursor on **Auto** (Cost/classic if available). Agent cannot change it.
- **Kaggle auth:** personal token file required for Objective 2 completion.
- **Databricks Free Edition:** workspace login pending.
- **Terraform / Helm / kind:** not installed — needed before Objectives 11–12.
- **Paid APIs/cloud:** no purchase without approval.

### Verify locally

```powershell
pip install -r backend/requirements.txt
python -m data.generators.generate --seed 360 --output data/samples
ruff check data backend tests
pytest -q
uvicorn backend.app.main:app --port 8000
# Publisher (private)
& "$env:USERPROFILE\.datapulse-publisher\publisher.ps1" -Action status
& "$env:USERPROFILE\.datapulse-publisher\publisher.ps1" -Action dry-run
```
