param(
    [string]$FfmpegBin = "ffmpeg",
    [string]$FfprobeBin = "ffprobe",
    [string]$WhisperxBin = "whisperx",
    [string]$ApiKeyEnv = "OPENAI_API_KEY"
)

function Test-Binary {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $command = Get-Command $Name -ErrorAction SilentlyContinue
    if ($null -ne $command) {
        [pscustomobject]@{
            Name = $Name
            Found = $true
            Path = $command.Source
        }
        return
    }

    [pscustomobject]@{
        Name = $Name
        Found = $false
        Path = ""
    }
}

$checks = @(
    (Test-Binary -Name $FfmpegBin),
    (Test-Binary -Name $FfprobeBin),
    (Test-Binary -Name $WhisperxBin)
)

$checks | Format-Table -Auto Name, Found, Path

$projectRoot = Split-Path -Parent $PSScriptRoot
$envFile = Join-Path $projectRoot ".env.local"
$apiKey = [Environment]::GetEnvironmentVariable($ApiKeyEnv)

if ([string]::IsNullOrWhiteSpace($apiKey) -and (Test-Path -LiteralPath $envFile)) {
    $line = Get-Content -LiteralPath $envFile | Where-Object { $_ -match "^$ApiKeyEnv=" } | Select-Object -First 1
    if (-not [string]::IsNullOrWhiteSpace($line)) {
        $apiKey = ($line -split "=", 2)[1]
    }
}

if ([string]::IsNullOrWhiteSpace($apiKey)) {
    Write-Host "$ApiKeyEnv is not set." -ForegroundColor Yellow
} else {
    Write-Host "$ApiKeyEnv is set." -ForegroundColor Green
}
