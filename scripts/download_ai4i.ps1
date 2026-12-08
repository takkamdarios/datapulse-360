# Download AI4I 2020 Predictive Maintenance from UCI (licensed public dataset).
# Raw files stay under data/raw/ (gitignored). Never commit the zip/csv.
$ErrorActionPreference = 'Stop'
$dest = Join-Path $PSScriptRoot '..\data\raw\ai4i'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$zip = Join-Path $dest 'ai4i2020.zip'
$url = 'https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip'
Write-Host "Downloading $url"
curl.exe -L --fail --retry 3 -o $zip $url
Expand-Archive -Path $zip -DestinationPath (Join-Path $dest 'extracted') -Force
Get-FileHash $zip -Algorithm SHA256 | Format-List
Write-Host 'Done. Update docs/dataset-registry.md if hashes/dates change.'
