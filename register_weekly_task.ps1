# Register a Windows scheduled task that opens the booking page every Saturday and Sunday at 09:00.
#
# The site lets you book up to 7 days ahead, so next Saturday's courts first show up
# on Saturday and next Sunday's on Sunday.
#
# Works on any Windows computer straight after "git clone": nothing in here is tied
# to one machine. With Python installed the task runs open_booking.py (which keeps a
# log); without Python it opens the page directly.
#
# Usage (from this folder):
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Time 00:01
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Day Monday -Time 20:00
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Day "Saturday,Sunday"
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -NoPython
#   powershell -ExecutionPolicy Bypass -File register_weekly_task.ps1 -Remove
#
# The task runs as the signed-in user, so the page shows up in your own browser.
# If the computer is off at that time, the task runs at the next sign-in.
param(
    [string]$Time = "09:00",
    [string]$Day = "Saturday,Sunday",
    [string]$TaskName = "open_badminton_booking",
    [switch]$NoPython,
    [switch]$Remove
)

$ErrorActionPreference = "Stop"

# The same address as BOOKING_URL in open_booking.py. Used only when there is no Python.
$bookingUrl = "https://bwd.xuanen.com.tw/wd25.aspx?Module=net_booking&files=booking_before&PT=1"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output "Removed the scheduled task '$TaskName'."
    exit 0
}

# "Saturday,Sunday" -> the two days. Stops with a clear message on a misspelt day.
$days = $Day.Split(",") | ForEach-Object { [System.DayOfWeek]$_.Trim() }

# pythonw.exe runs without flashing a black console window; fall back to python.exe.
$python = $null
if (-not $NoPython) {
    $python = Get-Command pythonw -ErrorAction SilentlyContinue
    if (-not $python) { $python = Get-Command python -ErrorAction SilentlyContinue }
}

if ($python) {
    $script = Join-Path $PSScriptRoot "open_booking.py"
    if (-not (Test-Path $script)) { throw "Cannot find $script" }
    $action = New-ScheduledTaskAction -Execute $python.Source -Argument "`"$script`"" -WorkingDirectory $PSScriptRoot
    $runs = "$($python.Source) `"$script`""
} else {
    # No Python on this computer: let Windows hand the address to the default browser.
    $action = New-ScheduledTaskAction -Execute "rundll32.exe" -Argument "url.dll,FileProtocolHandler `"$bookingUrl`""
    $runs = "the booking page directly, without Python (so no log file is written)"
}

$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $days -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Every $($days -join ' and '): open the badminton booking page in the default browser." -Force | Out-Null

Write-Output "Registered '$TaskName': every $($days -join ' and ') at $Time."
Write-Output "Runs: $runs"
if ($python) { Write-Output "Log file: $(Join-Path $PSScriptRoot 'logs\open_booking.log')" }
