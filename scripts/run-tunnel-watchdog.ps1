$ErrorActionPreference = 'Stop'
$python = & (Join-Path $PSScriptRoot 'resolve-python.ps1')
& (Join-Path $PSScriptRoot 'assert-safe-for-tunnel.ps1')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$tools = Join-Path $PSScriptRoot 'tunnel'
if (-not (Test-Path -LiteralPath (Join-Path $tools 'node_modules\tunnelmole\dist\bin\tunnelmole.js'))) {
    & npm.cmd ci --prefix $tools --no-audit --no-fund --ignore-scripts
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $python (Join-Path $PSScriptRoot 'tunnel_watchdog.py')
exit $LASTEXITCODE
