param(
    [switch]$ForceInstall
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "=== Turtle Investment Framework - Environment Setup ==="
Write-Host "Project root: $ProjectRoot"
Write-Host ""

$VenvDir = Join-Path $ProjectRoot ".venv"
$PythonBin = Join-Path $VenvDir "Scripts\python.exe"

function Test-PythonCandidate {
    param(
        [string]$File,
        [string[]]$Arguments = @()
    )

    $resolved = Get-Command $File -ErrorAction SilentlyContinue
    if (-not $resolved) {
        return $null
    }

    try {
        $versionText = & $File @Arguments -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')" 2>$null
        if (-not $versionText) {
            return $null
        }

        $parts = $versionText.Trim().Split(".")
        $major = [int]$parts[0]
        $minor = [int]$parts[1]
        if ($major -gt 3 -or ($major -eq 3 -and $minor -ge 10)) {
            return [pscustomobject]@{
                File = $File
                Arguments = $Arguments
                Version = $versionText.Trim()
            }
        }
    } catch {
        return $null
    }

    return $null
}

Write-Host "[1/5] Setting up Python environment..."

$PythonCandidates = @(
    @{ File = "python"; Arguments = @() },
    @{ File = "py"; Arguments = @("-3.14") },
    @{ File = "py"; Arguments = @("-3.13") },
    @{ File = "py"; Arguments = @("-3.12") },
    @{ File = "py"; Arguments = @("-3.11") },
    @{ File = "py"; Arguments = @("-3.10") },
    @{ File = "python3"; Arguments = @() }
)

$PythonSys = $null
foreach ($candidate in $PythonCandidates) {
    $PythonSys = Test-PythonCandidate -File $candidate.File -Arguments $candidate.Arguments
    if ($PythonSys) {
        break
    }
}

if (-not $PythonSys) {
    Write-Error "No Python >= 3.10 found. Install Python 3.10+ and make it available as 'python' or via the Python Launcher 'py'."
}

$VenvJustCreated = $false
if (-not (Test-Path $PythonBin)) {
    Write-Host "  Creating venv at $VenvDir (Python $($PythonSys.Version)) ..."
    & $PythonSys.File @($PythonSys.Arguments + @("-m", "venv", $VenvDir))
    $VenvJustCreated = $true
}

Write-Host "  Python: $(& $PythonBin --version)"
Write-Host "  Using: $PythonBin"

Write-Host "[2/5] Installing Python dependencies..."
if ($VenvJustCreated -or $ForceInstall) {
    & $PythonBin -m pip install -q -r requirements.txt
    Write-Host "  Dependencies installed."
} else {
    Write-Host "  Skipped (venv exists). Use '.\init.ps1 -ForceInstall' to reinstall."
}

Write-Host "[3/5] Checking Tushare token..."
$EnvFile = Join-Path $ProjectRoot ".env"
if (Test-Path $EnvFile) {
    Get-Content $EnvFile -Encoding utf8 | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#") -or -not $line.Contains("=")) {
            return
        }
        $key, $value = $line.Split("=", 2)
        $key = $key.Trim()
        $value = $value.Trim().Trim("'").Trim('"')
        if ($key -and -not [Environment]::GetEnvironmentVariable($key, "Process")) {
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
        }
    }
    Write-Host "  Loaded .env file"
}

if (-not $env:TUSHARE_TOKEN) {
    Write-Host "  WARNING: TUSHARE_TOKEN not set"
    Write-Host "  Option 1: Copy-Item .env.sample .env; then edit .env"
    Write-Host "  Option 2: `$env:TUSHARE_TOKEN='your_token_here'"
    Write-Host "  Tests requiring live API will be skipped"
} else {
    Write-Host "  TUSHARE_TOKEN: set ($($env:TUSHARE_TOKEN.Length) chars)"
}

Write-Host "[4/5] Ensuring output directory..."
New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "output") | Out-Null

Write-Host "[5/5] Running verification tests..."
& $PythonBin -m pytest tests/ -x -q --tb=short 2>&1 | Select-Object -Last 5

Write-Host ""
Write-Host "=== Setup complete ==="
Write-Host "To run: .\.venv\Scripts\python.exe scripts\tushare_collector.py --code 600887.SH --output output\data_pack_market.md"
