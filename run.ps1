# VideoMMO Studio launcher. First run creates .venv and installs everything.
#   ./run.ps1              -> http://127.0.0.1:8780
#   ./run.ps1 --port 9000
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $py)) {
    Write-Host "Creating Python environment (.venv)..." -ForegroundColor Cyan
    python -m venv .venv
    & $py -m pip install --upgrade pip
    # CPU build of PyTorch. For an NVIDIA GPU with >= 6 GB VRAM use e.g. --index-url https://download.pytorch.org/whl/cu126
    & $py -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
    & $py -m pip install -r requirements.txt
}

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Warning "ffmpeg not found in PATH. Install it with: winget install Gyan.FFmpeg"
}

$env:PYTHONUTF8 = "1"
& $py -X utf8 -m app.server --open @args
