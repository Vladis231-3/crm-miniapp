$ErrorActionPreference = 'Stop'
$env:RUN_EMBEDDED_BOT = 'false'
$python = & (Join-Path $PSScriptRoot 'resolve-python.ps1')
Set-Location -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'backend')
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8765
exit $LASTEXITCODE
