$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
docker compose up -d --build api
Start-Sleep -Seconds 5
curl.exe -s http://127.0.0.1:8360/health
Write-Host ''
docker compose ps
