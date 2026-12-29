$ErrorActionPreference = "Stop"

$workDir = Split-Path -Parent $PSScriptRoot
$scriptPath = Join-Path $PSScriptRoot "run-tunnel-watchdog.ps1"
$sha = [System.Security.Cryptography.SHA256]::Create()
try {
    $key = [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($workDir.ToLowerInvariant()))).Substring(0, 11)
} finally {
    $sha.Dispose()
}
$taskName = "Concept1 Tunnel Watchdog $key"

$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -WorkingDirectory $workDir `
    -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$scriptPath`""

$triggerAtLogon = New-ScheduledTaskTrigger -AtLogOn
$triggerOnStart = New-ScheduledTaskTrigger -AtStartup

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit (New-TimeSpan -Days 3650) `
    -StartWhenAvailable

$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger @($triggerAtLogon, $triggerOnStart) `
    -Settings $settings `
    -Principal $principal `
    -Description "Maintains CRM tunnel and polling processes for this project." `
    -Force | Out-Null

Start-ScheduledTask -TaskName $taskName
Write-Output "Scheduled task '$taskName' installed and started."
