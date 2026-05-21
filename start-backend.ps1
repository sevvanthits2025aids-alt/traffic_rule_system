# Start DriveLegal backend from the repository root
# Usage: .\start-backend.ps1
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $root
if (-Not (Test-Path ".venv\Scripts\Activate.ps1")) {
    Write-Error "Virtual environment not found. Create it first with: python -m venv .venv"
    exit 1
}
. .\venv\Scripts\Activate.ps1
python app.py
