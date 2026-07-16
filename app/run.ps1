$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if (-not $env:API_KEY) {
    $env:API_KEY = "secret-key-123"
}

python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
