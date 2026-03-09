param(
    [string]$Path = ""
)

# OpenClaw Migration Tool - Import
$WORKSPACE_DIR = "D:\openclaw\workspace"

function Find-Package {
    param([string]$name)
    
    if (Test-Path $name) { return $name }
    
    $exportsDir = "C:\temp\openclaw\exports"
    if (Test-Path $exportsDir) {
        $items = Get-ChildItem $exportsDir -Directory | Where-Object { $_.Name -like "*$name*" }
        foreach ($item in $items) {
            if (Test-Path (Join-Path $item.FullName "workspace")) {
                return $item.FullName
            }
        }
    }
    return $null
}

Write-Host "OpenClaw Import Tool" -ForegroundColor Cyan

if ([string]::IsNullOrWhiteSpace($Path)) {
    $Path = Read-Host "Enter export package path or name"
}

$packagePath = Find-Package -name $Path

if (-not $packagePath) {
    Write-Host "Package not found: $Path" -ForegroundColor Red
    exit 1
}

Write-Host "Found: $packagePath" -ForegroundColor Green

$workspacePath = Join-Path $packagePath "workspace"

if (-not (Test-Path $workspacePath)) {
    Write-Host "Invalid package (no workspace folder)" -ForegroundColor Red
    exit 1
}

$contents = Get-ChildItem $workspacePath
Write-Host "`nAvailable files:" -ForegroundColor Cyan
$contents | Where-Object { -not $_.PSIsContainer } | ForEach-Object { Write-Host "  - $($_.Name)" }
Write-Host "`nAvailable dirs:" -ForegroundColor Cyan
$contents | Where-Object { $_.PSIsContainer } | ForEach-Object { Write-Host "  - $($_.Name)/" }

Write-Host "`nImport all? (y/n)" -ForegroundColor Yellow
$confirm = Read-Host

if ($confirm -ne "y" -and $confirm -ne "Y") {
    Write-Host "Cancelled" -ForegroundColor Gray
    exit 0
}

$imported = 0

foreach ($item in $contents) {
    $dst = Join-Path $WORKSPACE_DIR $item.Name
    if (Test-Path $dst) {
        Write-Host "  - $($item.Name) (skip, exists)" -ForegroundColor Gray
    } else {
        Copy-Item $item.FullName -Destination $dst -Recurse
        Write-Host "  + $($item.Name)" -ForegroundColor Green
        $imported++
    }
}

Write-Host "`nDone! Imported $imported items" -ForegroundColor Green
Write-Host "Restart OpenClaw to apply changes" -ForegroundColor Yellow
