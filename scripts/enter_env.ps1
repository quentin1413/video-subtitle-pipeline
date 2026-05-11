$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "project_env.ps1")

$projectRoot = Split-Path -Parent $PSScriptRoot
$paths = Get-ProjectPaths -ProjectRoot $projectRoot
Initialize-ProjectRuntimeEnvironment -Paths $paths

if (-not (Test-Path -LiteralPath $paths.PythonExe)) {
    throw "Project environment was not found at $($paths.EnvPrefix). Run F:\Codex_Project\Video_Subtitle_Pipeline\scripts\setup_conda_env.ps1 first."
}

Add-ProjectEnvToPath -Paths $paths
Set-Location $projectRoot

Write-Host "Activated project env: $($paths.EnvPrefix)" -ForegroundColor Green
Write-Host "Project root         : $projectRoot"
Write-Host "Python               : $($paths.PythonExe)"
Write-Host "Caches               : $($paths.CacheDir)"
Write-Host "Temp                 : $($paths.TempDir)"



