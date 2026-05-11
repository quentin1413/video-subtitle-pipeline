param(
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$ArgsList
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "project_env.ps1")

if (-not $ArgsList -or $ArgsList.Count -eq 0) {
    throw "Usage: F:\Codex_Project\Video_Subtitle_Pipeline\scripts\run_in_env.ps1 <command> [args...]"
}

$projectRoot = Split-Path -Parent $PSScriptRoot
$paths = Get-ProjectPaths -ProjectRoot $projectRoot
Initialize-ProjectRuntimeEnvironment -Paths $paths

if (Test-Path -LiteralPath $paths.PythonExe) {
    Add-ProjectEnvToPath -Paths $paths

    $command = $ArgsList[0]
    $commandArgs = @()
    if ($ArgsList.Count -gt 1) {
        $commandArgs = $ArgsList[1..($ArgsList.Count - 1)]
    }

    if ($command -ieq "python" -or $command -ieq "python.exe") {
        $command = $paths.PythonExe
    } elseif ($command -ieq "pip" -or $command -ieq "pip.exe") {
        $command = Join-Path $paths.ScriptsDir "pip.exe"
    }

    & $command @commandArgs
    exit $LASTEXITCODE
}

$condaExe = Get-CondaExecutable
if (-not $condaExe) {
    throw "Project environment not found at $($paths.EnvPrefix), and Conda could not be located automatically. Run F:\Codex_Project\Video_Subtitle_Pipeline\scripts\setup_conda_env.ps1 after confirming your Conda install path."
}

& $condaExe run --prefix $paths.EnvPrefix --no-capture-output @ArgsList
exit $LASTEXITCODE



