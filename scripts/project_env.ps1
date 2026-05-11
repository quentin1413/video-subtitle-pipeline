function Get-ProjectPaths {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ProjectRoot,
        [string]$EnvPrefix,
        [string]$PkgsDir,
        [string]$CacheDir,
        [string]$TempDir
    )

    if (-not $EnvPrefix) {
        $EnvPrefix = Join-Path $ProjectRoot ".conda-env"
    }
    if (-not $PkgsDir) {
        $PkgsDir = Join-Path $ProjectRoot ".conda-pkgs"
    }
    if (-not $CacheDir) {
        $CacheDir = Join-Path $ProjectRoot ".cache"
    }
    if (-not $TempDir) {
        $TempDir = Join-Path $ProjectRoot ".tmp"
    }

    [pscustomobject]@{
        ProjectRoot = $ProjectRoot
        EnvPrefix   = $EnvPrefix
        PkgsDir     = $PkgsDir
        CacheDir    = $CacheDir
        TempDir     = $TempDir
        PythonExe   = Join-Path $EnvPrefix "python.exe"
        ScriptsDir  = Join-Path $EnvPrefix "Scripts"
    }
}

function Initialize-ProjectRuntimeEnvironment {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Paths
    )

    foreach ($dir in @($Paths.EnvPrefix, $Paths.PkgsDir, $Paths.CacheDir, $Paths.TempDir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }

    $env:CONDA_PKGS_DIRS = $Paths.PkgsDir
    $env:PIP_CACHE_DIR = Join-Path $Paths.CacheDir "pip"
    $env:HF_HOME = Join-Path $Paths.CacheDir "huggingface"
    $env:HF_HUB_CACHE = Join-Path $Paths.CacheDir "huggingface\hub"
    $env:TORCH_HOME = Join-Path $Paths.CacheDir "torch"
    $env:XDG_CACHE_HOME = $Paths.CacheDir
    $env:NUMBA_CACHE_DIR = Join-Path $Paths.CacheDir "numba"
    $env:TRITON_CACHE_DIR = Join-Path $Paths.CacheDir "triton"
    $env:CUDA_CACHE_PATH = Join-Path $Paths.CacheDir "cuda"
    $env:TEMP = $Paths.TempDir
    $env:TMP = $Paths.TempDir
    $env:PYTHONPATH = Join-Path $Paths.ProjectRoot "src"
}

function Add-ProjectEnvToPath {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Paths
    )

    $pathEntries = @(
        $Paths.EnvPrefix
        (Join-Path $Paths.EnvPrefix "Scripts")
        (Join-Path $Paths.EnvPrefix "Library\bin")
        (Join-Path $Paths.EnvPrefix "Library\usr\bin")
        (Join-Path $Paths.EnvPrefix "Library\mingw-w64\bin")
    )

    $existing = @()
    if ($env:PATH) {
        $existing = $env:PATH -split ";"
    }

    $env:PATH = (($pathEntries + $existing) | Where-Object { $_ } | Select-Object -Unique) -join ";"
    $env:CONDA_PREFIX = $Paths.EnvPrefix
    $env:CONDA_DEFAULT_ENV = $Paths.EnvPrefix
}

function Get-CondaExecutable {
    $candidates = New-Object System.Collections.Generic.List[string]

    foreach ($value in @($env:CONDA_EXE, $env:MAMBA_EXE)) {
        if ($value) {
            $candidates.Add($value)
        }
    }

    foreach ($name in @("conda", "conda.exe")) {
        $command = Get-Command $name -ErrorAction SilentlyContinue
        if ($command -and $command.Source) {
            $candidates.Add($command.Source)
        }
    }

    $rootCandidates = @(
        "E:\MiniConda"
        (Join-Path $env:USERPROFILE "Miniconda3")
        (Join-Path $env:USERPROFILE "miniconda3")
        (Join-Path $env:USERPROFILE "Anaconda3")
        (Join-Path $env:LOCALAPPDATA "miniconda3")
        (Join-Path $env:LOCALAPPDATA "anaconda3")
    ) | Where-Object { $_ }

    foreach ($root in $rootCandidates | Select-Object -Unique) {
        foreach ($candidate in @(
            (Join-Path $root "Scripts\conda.exe")
            (Join-Path $root "condabin\conda.bat")
            (Join-Path $root "condabin\conda")
        )) {
            $candidates.Add($candidate)
        }
    }

    foreach ($candidate in $candidates | Select-Object -Unique) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate
        }
    }

    return $null
}
