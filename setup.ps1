# setup.ps1 - Windows PowerShell setup script

Write-Host "[START] Context Engineering Workflow Setup" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version
    Write-Host "[CHECK] $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[CROSS] Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Check Docker
Write-Host "Checking Docker installation..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "[CHECK] $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Docker not found. Install Docker Desktop to use Milvus." -ForegroundColor Yellow
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path ".venv")) {
    Write-Host "`nCreating virtual environment..." -ForegroundColor Yellow
    py -m venv .venv
    Write-Host "[CHECK] Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "`nInstalling Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "`n[CHECK] Setup complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Start Milvus: docker compose up -d" -ForegroundColor White
Write-Host "2. Build index: py pipeline.py --index" -ForegroundColor White
Write-Host "3. Query: py pipeline.py 'your question'" -ForegroundColor White
Write-Host "4. Or start API: uvicorn app.app:app --reload --port 8000" -ForegroundColor White
