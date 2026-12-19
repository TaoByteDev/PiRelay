# Create the project virtual environment and install dev dependencies.
# Portable: project root is the parent of this scripts directory.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$venvPy = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPy)) {
    python -m venv (Join-Path $root ".venv")
}

Push-Location $root
try {
    & $venvPy -m pip install --upgrade pip
    & $venvPy -m pip install -e ".[dev]"
    if ($LASTEXITCODE -ne 0) { throw "pip install failed: $LASTEXITCODE" }
} finally {
    Pop-Location
}
