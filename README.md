# OpenClaw Migration Tool

Export/Import OpenClaw configuration with presets

## Usage

```powershell
# Export
powershell -File scripts/export.ps1 -Template minimal
powershell -File scripts/export.ps1 -Template full

# Import  
powershell -File scripts/import.ps1 -Path "openclaw-export-2026-03-09"
```

## Templates

- minimal: SOUL.md, USER.md, AGENTS.md
- standard: + TOOLS.md, HEARTBEAT.md, skills/
- full: All files and directories

## Author

OpenClaw User
