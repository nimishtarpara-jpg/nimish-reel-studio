$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root '.venv\Scripts\python.exe'
if (!(Test-Path $Python)) { throw "Virtual environment not found. Follow the README quick-start first." }
$Action = New-ScheduledTaskAction -Execute $Python -Argument '-m reel_studio.cli generate-next' -WorkingDirectory $Root
$Trigger = New-ScheduledTaskTrigger -Daily -At 8:00AM
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'NimishReelStudioDaily' -Action $Action -Trigger $Trigger -Settings $Settings -Description 'Render the next queued Reel locally. Does not publish.' -Force | Out-Null
Write-Host 'Daily local Reel generation scheduled for 8:00 AM.' -ForegroundColor Green
Write-Host 'This task only renders a local MP4. It never publishes.'
