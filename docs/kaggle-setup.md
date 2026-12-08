# Kaggle authentication — one precise action

Kaggle CLI is installed (`kaggle.exe`) but **not authenticated**.

Run **one** of:

```powershell
kaggle auth login
```

or create an API token at https://www.kaggle.com/settings/api and place `kaggle.json` in `%USERPROFILE%\.kaggle\` (never commit).

Then:

```powershell
.\scripts\download_kaggle_dataset.ps1
```

This downloads AI4I (Kaggle mirror) and IT Service Tickets into `data/raw/kaggle/` (gitignored). Objective 2 stays incomplete until this succeeds.
