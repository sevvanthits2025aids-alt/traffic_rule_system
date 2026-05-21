# Start the React frontend dev server
# Usage: .\start-frontend.ps1
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $root\frontend
npm install
npm run dev
