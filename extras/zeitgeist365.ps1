<#
  Zeitgeist365 desktop wallpaper for Windows. Sets today's screenshot, with the date and quote, as your wallpaper.

  Try it once:          powershell -ExecutionPolicy Bypass -File .\zeitgeist365.ps1
  Do it every day:      powershell -ExecutionPolicy Bypass -File .\zeitgeist365.ps1 -Install
  Stop doing it:        powershell -ExecutionPolicy Bypass -File .\zeitgeist365.ps1 -Uninstall

  No admin rights needed. It only writes to %LOCALAPPDATA%\Zeitgeist365 and one scheduled task.
#>
param([string]$Site = 'https://enragedantelope.github.io/Zeitgeist365/', [switch]$Install, [switch]$Uninstall)
$ErrorActionPreference = 'Stop'
$Site = $Site.TrimEnd('/') + '/'
$dir = Join-Path $env:LOCALAPPDATA 'Zeitgeist365'
$task = 'Zeitgeist365 wallpaper'

if ($Uninstall) {
  Unregister-ScheduledTask -TaskName $task -Confirm:$false
  Write-Host "Done. The daily change is off. Your current wallpaper stays until you pick another."
  return
}

New-Item -ItemType Directory -Force -Path $dir | Out-Null

if ($Install) {
  $copy = Join-Path $dir 'zeitgeist365.ps1'
  if ($PSCommandPath -ne $copy) { Copy-Item -LiteralPath $PSCommandPath -Destination $copy -Force }
  $arguments = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "{0}" -Site "{1}"' -f $copy, $Site
  $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arguments
  $trigger = New-ScheduledTaskTrigger -Daily -At '00:05'
  # StartWhenAvailable: if the PC was off at 00:05, run as soon as it is on again
  $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
  Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
  Write-Host "Installed. Your wallpaper will change just after midnight, or when you next turn the PC on."
}

[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
$today = (Get-Date).ToString('MM-dd', [Globalization.CultureInfo]::InvariantCulture)
$day = Invoke-RestMethod -Uri "${Site}api/$today.json" -UseBasicParsing
$pick = $day.options | Where-Object { $_.main } | Get-Random   # the ones that say the date
$file = Join-Path $dir "$($pick.id).jpg"
Invoke-WebRequest -Uri "${Site}cards/$($pick.id).jpg" -OutFile $file -UseBasicParsing

Set-ItemProperty -Path 'HKCU:\Control Panel\Desktop' -Name WallpaperStyle -Value '10'   # 10 = Fill
Set-ItemProperty -Path 'HKCU:\Control Panel\Desktop' -Name TileWallpaper -Value '0'
Add-Type -Namespace Zeitgeist365 -Name Desktop -MemberDefinition '[DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool SystemParametersInfo(uint action, uint param, string value, uint flags);'
if (-not [Zeitgeist365.Desktop]::SystemParametersInfo(20, 0, $file, 3)) { throw 'Windows refused to change the wallpaper.' }

# Keep only today's picture
Get-ChildItem -LiteralPath $dir -Filter '*.jpg' | Where-Object { $_.FullName -ne $file } | Remove-Item -Force
Write-Host "$($day.day): $($pick.title) ($($pick.show))"
