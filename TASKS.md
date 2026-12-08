# TASKS — DataPulse 360

## Current focus (2026-12-08 → 2026-12-13)

**Highest-priority incomplete mandatory work:** finish Objective 1 evidence (CI + publisher) → Objective 2 (genuine Kaggle download).

### Next step (resume here)

1. Confirm GitHub Actions CI on first `develop` push; fix if red.
2. Install Kaggle CLI (`pip install kaggle`), place personal `kaggle.json` in `%USERPROFILE%\.kaggle\` (never commit), download AI4I or IT tickets into `data/raw/`, update `docs/dataset-registry.md`.
3. Scaffold local PySpark Bronze→Silver→Gold under `databricks/` with unit tests (Objective 3).
4. Start Databricks Free Edition auth checklist in `docs/learning/`.

### Done this session

- [x] Public repo `takkamdarios/datapulse-360` (visibility PUBLIC)
- [x] `develop` branch, MIT license, `.gitignore`, `.env.example`
- [x] Repo layout + core docs + objective tracker
- [x] Fixed-seed synthetic generators + `data/samples` + registry draft
- [x] FastAPI health + portfolio endpoints + tests (3 passed)
- [x] GitHub Actions CI workflow
- [x] Private publisher at `%USERPROFILE%\.datapulse-publisher\` (outside Git)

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
