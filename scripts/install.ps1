$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    py -3.12 -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -e ".[ocr-tesseract]"
Write-Host "Installation terminée. Activez avec .\.venv\Scripts\Activate.ps1"
