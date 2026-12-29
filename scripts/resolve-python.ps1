$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if ($env:CRM_PYTHON) {
    (Get-Command -Name $env:CRM_PYTHON -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
    return
}
foreach ($candidate in @('backend\.venv\Scripts\python.exe', '.venv\Scripts\python.exe')) {
    $location = Join-Path $root $candidate
    if (Test-Path -LiteralPath $location -PathType Leaf) {
        $location
        return
    }
}
(Get-Command -Name python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
