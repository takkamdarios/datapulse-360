# Requires one-time auth:  kaggle auth login
# Or place API token per https://www.kaggle.com/settings/api  (never commit it)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$dest = 'data/raw/kaggle'
New-Item -ItemType Directory -Force -Path $dest | Out-Null

Write-Host 'Checking Kaggle auth...'
kaggle datasets list -s ai4i --max-size 1 | Out-Null
if ($LASTEXITCODE -ne 0) {
  Write-Host @'
Kaggle authentication required (one-time):
  1) Open https://www.kaggle.com/settings/api
  2) Create token OR run: kaggle auth login
  3) Re-run: .\scripts\download_kaggle_dataset.ps1
'@
  exit 2
}

kaggle datasets download -d stephanmatzka/predictive-maintenance-dataset-ai4i-2020 -p "$dest/ai4i" --unzip
kaggle datasets download -d adisongoh/it-service-ticket-classification-dataset -p "$dest/it-tickets" --unzip
Write-Host 'Downloads complete under data/raw/kaggle/ (gitignored). Update docs/dataset-registry.md.'
