$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
if (-not (Test-Path 'data/samples/applications.csv')) {
  python -m data.generators.generate --seed 360 --output data/samples
}
if (-not (Test-Path 'data/gold/management_kpis/management_kpis.parquet')) {
  python -m data.pipelines.run_medallion --with-ml
}
Write-Host 'Starting DataPulse API on http://127.0.0.1:8360'
uvicorn backend.app.main:app --host 127.0.0.1 --port 8360
