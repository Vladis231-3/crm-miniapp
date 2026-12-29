$ErrorActionPreference = 'Stop'
$python = & (Join-Path $PSScriptRoot 'resolve-python.ps1')
Set-Location -LiteralPath (Join-Path (Split-Path -Parent $PSScriptRoot) 'backend')
& $python (Join-Path (Get-Location).Path 'bot.py')
exit $LASTEXITCODE
