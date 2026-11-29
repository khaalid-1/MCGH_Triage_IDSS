$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$streamlit = Join-Path $PSScriptRoot ".venv\Scripts\streamlit.exe"

if (-not (Test-Path -LiteralPath $python)) {
    Write-Host "Creating the project virtual environment..." -ForegroundColor Cyan
    py -3 -m venv .venv
}

if (-not (Test-Path -LiteralPath $streamlit)) {
    Write-Host "Installing the project libraries..." -ForegroundColor Cyan
    & $python -m pip install -r requirements.txt
}

Write-Host "Starting MCGH Patient Triage IDSS..." -ForegroundColor Green
& $streamlit run app.py
