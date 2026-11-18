param([int]$Port = 8000)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) { throw 'Run .\scripts\setup.ps1 first.' }
    if (-not (Test-Path -LiteralPath 'web/dist/index.html')) { throw 'Run npm.cmd --prefix web run build first.' }
    Write-Output "Genre Studio: http://127.0.0.1:$Port (Ctrl+C to stop)"
    & '.venv/Scripts/python.exe' -m genre_detector.cli serve --port $Port
} finally {
    Pop-Location
}
