param(
    [string]$Template = "minimal"
)

# OpenClaw Migration Tool - Export
$WORKSPACE_DIR = "D:\openclaw\workspace"
$EXPORT_DIR = "C:\temp\openclaw\exports"

$TEMPLATES = @{
    "minimal" = @{files = @("SOUL.md","USER.md","AGENTS.md"); dirs = @()}
    "standard" = @{files = @("SOUL.md","USER.md","AGENTS.md","TOOLS.md","HEARTBEAT.md"); dirs = @("skills")}
    "full" = @{files = @("SOUL.md","MEMORY.md","USER.md","AGENTS.md","TOOLS.md","HEARTBEAT.md","IDENTITY.md"); dirs = @("skills","scripts","memory")}
}

Write-Host "OpenClaw Export Tool" -ForegroundColor Cyan
Write-Host "Template: $Template"

if (-not $TEMPLATES.ContainsKey($Template)) {
    Write-Host "Invalid template, using minimal" -ForegroundColor Yellow
    $Template = "minimal"
}

$template = $TEMPLATES[$Template]

$timestamp = Get-Date -Format "yyyy-MM-dd"
$exportPath = Join-Path $EXPORT_DIR "openclaw-export-$timestamp"

$i = 1
while (Test-Path $exportPath) {
    $exportPath = Join-Path $EXPORT_DIR "openclaw-export-$timestamp-$i"
    $i++
}

New-Item -ItemType Directory -Force -Path $exportPath | Out-Null
$workspacePath = Join-Path $exportPath "workspace"
New-Item -ItemType Directory -Force -Path $workspacePath | Out-Null

Write-Host "Exporting to: $exportPath" -ForegroundColor Yellow

$exported = @()

foreach ($file in $template.files) {
    $src = Join-Path $WORKSPACE_DIR $file
    if (Test-Path $src) {
        Copy-Item $src -Destination $workspacePath
        $exported += $file
        Write-Host "  + $file" -ForegroundColor Green
    }
}

foreach ($dir in $template.dirs) {
    $src = Join-Path $WORKSPACE_DIR $dir
    if (Test-Path $src) {
        $dst = Join-Path $workspacePath $dir
        Copy-Item $src -Destination $dst -Recurse -Force
        $exported += "$dir/"
        Write-Host "  + $dir/" -ForegroundColor Green
    }
}

$readme = @"
# OpenClaw Export
Time: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
Template: $Template

## Exported
$($exported | ForEach-Object { "- $_" } | Out-String)

## Usage
1. Copy workspace to your OpenClaw
2. Restart

---
Migration Tool
"@

$readme | Out-File (Join-Path $exportPath "README.md") -Encoding UTF8

Write-Host "`nDone! $exportPath" -ForegroundColor Green
