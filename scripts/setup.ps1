$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $projectRoot
try {
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
        py -3.11 -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.11, then run setup again.' }
    }
    & '.venv/Scripts/python.exe' -m pip install --use-feature=truststore --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw 'Could not update pip.' }
    & '.venv/Scripts/python.exe' -m pip install -r requirements-lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Could not install the tested dependency versions.' }
    & '.venv/Scripts/python.exe' -m pip install -e '.[dev]' --no-deps
    if ($LASTEXITCODE -ne 0) { throw 'Could not install Python dependencies.' }
    $env:NODE_USE_SYSTEM_CA = '1'
    npm.cmd --prefix web ci
    if ($LASTEXITCODE -ne 0) { throw 'Could not install frontend dependencies. Install Node.js 22.12 or newer.' }
    npm.cmd --prefix web run build
    if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed.' }
    Write-Output 'Setup complete. Run .\Start-GenreStudio.ps1'
} finally {
    Pop-Location
}
