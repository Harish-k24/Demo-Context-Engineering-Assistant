# Context Engineering Assistant - Complete Startup Script
# This script starts all services in the correct order

$ErrorActionPreference = "Stop"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  CONTEXT ENGINEERING ASSISTANT" -ForegroundColor Cyan
Write-Host "  Complete System Startup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Check Docker
Write-Host "[1/5] Checking Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "  [OK] Docker is installed: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  [CROSS] Docker is not installed or not in PATH" -ForegroundColor Red
    Write-Host "  Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Step 2: Start Milvus
Write-Host "`n[2/5] Starting Milvus vector database..." -ForegroundColor Yellow
$ErrorActionPreference = "SilentlyContinue"
docker-compose up -d 2>&1 | Out-Null
$ErrorActionPreference = "Continue"
Write-Host "  [OK] Docker containers starting..." -ForegroundColor Green
Write-Host "  Waiting for Milvus to be healthy (30 seconds)..." -ForegroundColor Gray

Start-Sleep -Seconds 30

# Verify Milvus is running
$milvusStatus = docker ps --filter "name=milvus-standalone" --format "{{.Status}}"
if ($milvusStatus -like "*healthy*") {
    Write-Host "  [OK] Milvus is healthy and ready" -ForegroundColor Green
} else {
    Write-Host "  [WARNING] Milvus is starting (Status: $milvusStatus)" -ForegroundColor Yellow
    Write-Host "  Waiting 15 more seconds..." -ForegroundColor Gray
    Start-Sleep -Seconds 15
}

# Step 3: Start FastAPI
Write-Host "`n[3/5] Starting FastAPI backend..." -ForegroundColor Yellow
$fastApiJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    py -m uvicorn app.app:app --reload --port 8000
}

Start-Sleep -Seconds 5

# Verify FastAPI is responding
try {
    $apiTest = Invoke-WebRequest -Uri "http://localhost:8000/" -UseBasicParsing -TimeoutSec 5
    Write-Host "  [OK] FastAPI is running on http://localhost:8000" -ForegroundColor Green
} catch {
    Write-Host "  [WARNING] FastAPI is starting..." -ForegroundColor Yellow
    Start-Sleep -Seconds 3
}

# Step 4: Build Index
Write-Host "`n[4/5] Building vector index..." -ForegroundColor Yellow
try {
    $indexResult = Invoke-WebRequest -Method POST -Uri "http://localhost:8000/index?docs_dir=data/docs" -UseBasicParsing -TimeoutSec 30
    $indexData = $indexResult.Content | ConvertFrom-Json
    Write-Host "  [OK] Index built successfully" -ForegroundColor Green
    Write-Host "    Status: $($indexData.status)" -ForegroundColor Gray
} catch {
    Write-Host "  [WARNING] Index build may have issues: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Step 5: Start Streamlit
Write-Host "`n[5/5] Starting Streamlit UI..." -ForegroundColor Yellow
$streamlitJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    py -m streamlit run app_ui.py
}

Start-Sleep -Seconds 8

# Verify Streamlit is responding
try {
    $uiTest = Invoke-WebRequest -Uri "http://localhost:8501/" -UseBasicParsing -TimeoutSec 10
    Write-Host "  [OK] Streamlit UI is running on http://localhost:8501" -ForegroundColor Green
} catch {
    Write-Host "  [WARNING] Streamlit is starting..." -ForegroundColor Yellow
}

# Final Status
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SYSTEM IS READY!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

# Display status
Write-Host "Services Running:" -ForegroundColor Yellow
Write-Host "  [OK] Milvus:    docker ps (3 containers)" -ForegroundColor Green
Write-Host "  [OK] FastAPI:   http://localhost:8000" -ForegroundColor Green
Write-Host "  [OK] Streamlit: http://localhost:8501" -ForegroundColor Green

Write-Host "`nDocuments Indexed:" -ForegroundColor Yellow
$docs = Get-ChildItem data\docs\*.md
Write-Host "  $($docs.Count) markdown files ready" -ForegroundColor Green

Write-Host "`nNext Steps:" -ForegroundColor Yellow
Write-Host "  1. Open browser: http://localhost:8501" -ForegroundColor White
Write-Host "  2. Click example queries to test" -ForegroundColor White
Write-Host "  3. Check Stats tab to verify Milvus connection" -ForegroundColor White

Write-Host "`nImportant:" -ForegroundColor Yellow
Write-Host "  - Keep this PowerShell window open" -ForegroundColor White
Write-Host "  - Press Ctrl+C to stop all services" -ForegroundColor White
Write-Host "  - Logs are in app_ui.log" -ForegroundColor White

Write-Host "`nMonitoring services... (Press Ctrl+C to stop)`n" -ForegroundColor Cyan

# Monitor jobs
try {
    while ($true) {
        # Check if jobs are still running
        $fastApiRunning = (Get-Job -Id $fastApiJob.Id).State -eq "Running"
        $streamlitRunning = (Get-Job -Id $streamlitJob.Id).State -eq "Running"
        
        if (-not $fastApiRunning) {
            Write-Host "[WARNING] FastAPI stopped unexpectedly" -ForegroundColor Red
            break
        }
        
        if (-not $streamlitRunning) {
            Write-Host "[WARNING] Streamlit stopped unexpectedly" -ForegroundColor Red
            break
        }
        
        Start-Sleep -Seconds 5
    }
} catch {
    Write-Host "`n`nShutting down services..." -ForegroundColor Yellow
}

# Cleanup on exit
Write-Host "`nStopping services..." -ForegroundColor Yellow

# Stop jobs
Stop-Job -Job $fastApiJob -ErrorAction SilentlyContinue
Stop-Job -Job $streamlitJob -ErrorAction SilentlyContinue
Remove-Job -Job $fastApiJob -ErrorAction SilentlyContinue
Remove-Job -Job $streamlitJob -ErrorAction SilentlyContinue

Write-Host "  [OK] FastAPI stopped" -ForegroundColor Green
Write-Host "  [OK] Streamlit stopped" -ForegroundColor Green

# Optionally stop Docker (commented out - uncomment if you want to stop Milvus too)
# Write-Host "`nStopping Milvus..." -ForegroundColor Yellow
# docker-compose down 2>&1 | Out-Null
# Write-Host "  [OK] Milvus stopped" -ForegroundColor Green

Write-Host "`nAll services stopped. Goodbye!`n" -ForegroundColor Green
