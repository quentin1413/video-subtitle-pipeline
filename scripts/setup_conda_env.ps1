param(
    [string]$EnvPrefix = "F:\Codex_Project\Video_Subtitle_Pipeline\.conda-env",
    [string]$PkgsDir = "F:\Codex_Project\Video_Subtitle_Pipeline\.conda-pkgs",
    [string]$CacheDir = "F:\Codex_Project\Video_Subtitle_Pipeline\.cache",
    [string]$TempDir = "F:\Codex_Project\Video_Subtitle_Pipeline\.tmp"
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "project_env.ps1")

$projectRoot = Split-Path -Parent $PSScriptRoot
$paths = Get-ProjectPaths `
    -ProjectRoot $projectRoot `
    -EnvPrefix $EnvPrefix `
    -PkgsDir $PkgsDir `
    -CacheDir $CacheDir `
    -TempDir $TempDir
$envFile = Join-Path $projectRoot "environment.yml"
$condaExe = Get-CondaExecutable

Initialize-ProjectRuntimeEnvironment -Paths $paths

if (-not (Test-Path -LiteralPath $paths.PythonExe)) {
    if (-not $condaExe) {
        throw "Conda could not be located automatically. Expected one of the common installs like E:\MiniConda, or add Conda to PATH and rerun this script."
    }

    Write-Host "Creating project Conda env at $($paths.EnvPrefix)"
    & $condaExe env create --prefix $paths.EnvPrefix --file $envFile
} else {
    Write-Host "Project Conda env already exists at $($paths.EnvPrefix)"
}

& $paths.PythonExe -m pip install --upgrade pip setuptools wheel
& $paths.PythonExe -m pip install -e $projectRoot

Write-Host ""
Write-Host "Environment ready." -ForegroundColor Green
Write-Host "Env      : $($paths.EnvPrefix)"
Write-Host "Packages : $($paths.PkgsDir)"
Write-Host "Cache    : $($paths.CacheDir)"
Write-Host "Temp     : $($paths.TempDir)"
Write-Host ""
Write-Host "Activate in the current shell with:" -ForegroundColor Cyan
Write-Host ". F:\Codex_Project\Video_Subtitle_Pipeline\scripts\enter_env.ps1"



