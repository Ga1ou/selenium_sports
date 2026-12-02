# Register a Windows scheduled task that opens the booking page every Saturday and Sunday at 09:00.
#
# The site lets you book up to 7 days ahead, so next Saturday's courts first show up
# on Saturday and next Sunday's on Sunday.
#
# Usage (from this folder):
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Time 00:01
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Day Monday -Time 20:00
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Day "Saturday,Sunday"
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Remove
#
# The task runs as the signed-in user, so the page shows up in your own browser.
# If the computer is off at that time, the task runs at the next sign-in.
param(
    [string]$Time = "09:00",
    [string]$Day = "Saturday,Sunday",
    [string]$TaskName = "open_badminton_booking",
    [switch]$Remove
)

$ErrorActionPreference = "Stop"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output "Removed the scheduled task '$TaskName'."
    exit 0
}

# "Saturday,Sunday" -> the two days. Stops with a clear message on a misspelt day.
$days = $Day.Split(",") | ForEach-Object { [System.DayOfWeek]$_.Trim() }

# pythonw.exe runs without flashing a black console window; fall back to python.exe.
$python = Get-Command pythonw -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command python }
$python = $python.Source
$script = Join-Path $PSScriptRoot "open_booking.py"
if (-not (Test-Path $script)) { throw "Cannot find $script" }

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $days -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Every $($days -join ' and '): open the badminton booking page in the default browser." -Force | Out-Null

Write-Output "Registered '$TaskName': every $($days -join ' and ') at $Time."
Write-Output "Runs: $python `"$script`""
Write-Output "Log file: $(Join-Path $PSScriptRoot 'logs\open_booking.log')"
