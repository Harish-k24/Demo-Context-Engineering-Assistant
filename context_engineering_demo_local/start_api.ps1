# Start FastAPI Backend
Write-Host "Starting FastAPI backend on port 8000..." -ForegroundColor Cyan

Set-Location "d:\HK-CODE\x-Project\context_engineering_demo_local"

# Start uvicorn
py -m uvicorn app.app:app --port 8000 --host 0.0.0.0
