# Run the test suite and static checks with the project virtual environment.
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$venvPy = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) { $venvPy = "python" }

Push-Location $root
$results = @()

& $venvPy -m pytest tests -q -p no:cacheprovider
$results += "pytest=$LASTEXITCODE"

& $venvPy -m ruff check pirelay sdk tests
$results += "ruff=$LASTEXITCODE"

& $venvPy -m mypy pirelay
$results += "mypy=$LASTEXITCODE"

Pop-Location

$results | ForEach-Object { Write-Output $_ }
$bad = $results | Where-Object { $_ -ne "pytest=0" -and $_ -ne "ruff=0" -and $_ -ne "mypy=0" }
if ($bad) { exit 1 }
