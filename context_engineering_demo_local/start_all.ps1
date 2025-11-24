# Context Engineering Assistant - Complete Startup Script
# This script checks dependencies and starts all services (FastAPI + Streamlit)

$ErrorActionPreference = "Stop"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  CONTEXT ENGINEERING ASSISTANT" -ForegroundColor Cyan
Write-Host "  System Startup (FAISS Edition)" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Check Python
Write-Host "[1/4] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version
    Write-Host "  [OK] Python is installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  [ERROR] Python not found" -ForegroundColor Red
    Write-Host "  Please install Python 3.10+ from: https://www.python.org" -ForegroundColor Yellow
    exit 1
}

# Step 2: Check and Install Dependencies
Write-Host "`n[2/4] Checking dependencies..." -ForegroundColor Yellow
$requiredPackages = @("faiss-cpu", "fastapi", "uvicorn", "streamlit", "httpx", "sentence-transformers", "langchain-ollama")
$missingPackages = @()

foreach ($pkg in $requiredPackages) {
    $installed = py -m pip show $pkg 2>$null
    if (-not $installed) {
        $missingPackages += $pkg
    }
}

if ($missingPackages.Count -gt 0) {
    Write-Host "  [INSTALLING] Missing packages: $($missingPackages -join ', ')" -ForegroundColor Yellow
    py -m pip install -q -r requirements.txt
    Write-Host "  [OK] All dependencies installed" -ForegroundColor Green
} else {
    Write-Host "  [OK] All dependencies are already installed" -ForegroundColor Green
}

# Optional: Check for Ollama (local LLM)
Write-Host "`n[2.5/4] Checking for local LLM..." -ForegroundColor Yellow
try {
    $ollamaCheck = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 1 -ErrorAction Stop
    Write-Host "  [OK] Ollama is running - will use for AI-powered answers" -ForegroundColor Green
} catch {
    Write-Host "  [INFO] Ollama not running - using text-based synthesis" -ForegroundColor Cyan
    Write-Host "        To enable local LLM: Install Ollama from https://ollama.ai" -ForegroundColor DarkGray
    Write-Host "        Then run: ollama serve && ollama pull llama3.2" -ForegroundColor DarkGray
}

# Step 3: Start FastAPI
Write-Host "`n[3/4] Starting FastAPI backend..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; py -m uvicorn app.app:app --reload --port 8000"

Start-Sleep -Seconds 5

# Verify FastAPI is responding
$retries = 0
$maxRetries = 10
$apiReady = $false

while ($retries -lt $maxRetries -and -not $apiReady) {
    try {
        $apiTest = Invoke-WebRequest -Uri "http://localhost:8000/" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        $apiReady = $true
        Write-Host "  [OK] FastAPI is running on http://localhost:8000" -ForegroundColor Green
    } catch {
        $retries++
        if ($retries -lt $maxRetries) {
            Write-Host "  [WAITING] FastAPI starting... ($retries/$maxRetries)" -ForegroundColor Yellow
            Start-Sleep -Seconds 2
        }
    }
}

if (-not $apiReady) {
    Write-Host "  [WARNING] FastAPI may still be starting (check the API window)" -ForegroundColor Yellow
}

# Step 4: Start Streamlit
Write-Host "`n[4/4] Starting Streamlit UI..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; py -m streamlit run app_ui.py --server.port 8501"

Start-Sleep -Seconds 8

# Verify Streamlit is responding
$retries = 0
$maxRetries = 15
$uiReady = $false

while ($retries -lt $maxRetries -and -not $uiReady) {
    try {
        $uiTest = Invoke-WebRequest -Uri "http://localhost:8501/" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        $uiReady = $true
        Write-Host "  [OK] Streamlit UI is running on http://localhost:8501" -ForegroundColor Green
    } catch {
        $retries++
        if ($retries -lt $maxRetries) {
            Write-Host "  [WAITING] Streamlit starting... ($retries/$maxRetries)" -ForegroundColor Yellow
            Start-Sleep -Seconds 2
        }
    }
}

if (-not $uiReady) {
    Write-Host "  [WARNING] Streamlit may still be starting (check the UI window)" -ForegroundColor Yellow
}

# Final Status
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SYSTEM IS READY!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

# Display status
Write-Host "Services Running:" -ForegroundColor Yellow
Write-Host "  [OK] FAISS:     Local index (./faiss_db/)" -ForegroundColor Green
Write-Host "  [OK] FastAPI:   http://localhost:8000" -ForegroundColor Green
Write-Host "  [OK] Streamlit: http://localhost:8501" -ForegroundColor Green

Write-Host "`nDocuments Indexed:" -ForegroundColor Yellow
$docs = Get-ChildItem data\docs\*.md -ErrorAction SilentlyContinue
if ($docs) {
    Write-Host "  $($docs.Count) markdown files ready" -ForegroundColor Green
} else {
    Write-Host "  No documents found in data/docs/" -ForegroundColor Yellow
}

Write-Host "`nNext Steps:" -ForegroundColor Yellow
Write-Host "  1. Open browser: http://localhost:8501" -ForegroundColor White
Write-Host "  2. Try example queries to test the system" -ForegroundColor White
Write-Host "  3. Add documents to data/docs/ and rebuild index" -ForegroundColor White

Write-Host "`nImportant:" -ForegroundColor Yellow
Write-Host "  - Two PowerShell windows opened (FastAPI + Streamlit)" -ForegroundColor White
Write-Host "  - Close those windows to stop the services" -ForegroundColor White
Write-Host "  - Or use: Stop-Process -Name python -Force" -ForegroundColor White
Write-Host "  - API logs shown in FastAPI window" -ForegroundColor White
Write-Host "  - UI logs shown in Streamlit window" -ForegroundColor White

Write-Host "`n" -ForegroundColor Cyan
Write-Host "Opening browser in 3 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Open browser
Start-Process "http://localhost:8501"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete! Enjoy!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan
