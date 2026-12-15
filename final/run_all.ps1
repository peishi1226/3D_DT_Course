# Rebuilds the twin from the raw data.
# Usage (in final, with shadetwin active and Docker running): .\run_all.ps1
$steps = '01_download', '02_segments', '03_trees', '04_model_dsm', '05_shadows', '06_zonal', '07_indicators', '08_hotspots'
foreach ($s in $steps) {
    Write-Host "=== $s ===" -ForegroundColor Cyan
    python "scripts\$s.py"
    if ($LASTEXITCODE -ne 0) { throw "$s failed - fix it and run again" }
}
Write-Host "Done." -ForegroundColor Green