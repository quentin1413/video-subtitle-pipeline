param(
    [string]$BindHost = "127.0.0.1",
    [int]$Port = 8765,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$runScript = Join-Path $PSScriptRoot "run_in_env.ps1"
$url = "http://{0}:{1}" -f $BindHost, $Port

Write-Host ""
Write-Host "Subtitle Pipeline browser UI" -ForegroundColor Cyan
Write-Host "Project root: $projectRoot"
Write-Host "URL: $url"

# When binding to all interfaces, also print the LAN URL so colleagues know where to connect.
if ($BindHost -eq "0.0.0.0") {
    try {
        $lanIp = (Get-NetIPAddress -AddressFamily IPv4 |
            Where-Object { $_.InterfaceAlias -notmatch "Loopback" -and $_.IPAddress -notmatch "^169\." } |
            Select-Object -First 1).IPAddress
        if ($lanIp) {
            Write-Host ""
            Write-Host "  Local:   http://127.0.0.1:$Port" -ForegroundColor Green
            Write-Host "  LAN:     http://${lanIp}:$Port  <-- share this with colleagues" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "  Firewall tip: run once as Administrator to open the port:" -ForegroundColor DarkGray
            Write-Host "  netsh advfirewall firewall add rule name=`"SubtitlePipeline-$Port`" dir=in action=allow protocol=TCP localport=$Port" -ForegroundColor DarkGray
        }
    } catch {
        # Non-fatal — just skip the LAN IP display.
    }
}

Write-Host ""
Write-Host "Keep this window open while the local service is running."
Write-Host ""

if (-not $NoBrowser) {
    try {
        Start-Job -ScriptBlock {
            param($TargetUrl)
            Start-Sleep -Seconds 2
            Start-Process $TargetUrl | Out-Null
        } -ArgumentList $url | Out-Null
    }
    catch {
        Write-Warning "Could not open the browser automatically. You can open $url manually."
    }
}

& $runScript python -m subtitle_pipeline.webapp $BindHost $Port
