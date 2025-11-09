# launch.ps1 - Complete launcher for Context Engineering Assistant

Write-Host "[START] Context Engineering Assistant Launcher" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if in correct directory
if (-not (Test-Path "app_ui.py")) {
    Write-Host "[ERROR] Error: Please run this script from the project directory" -ForegroundColor Red
    Write-Host "   cd context_engineering_demo_local" -ForegroundColor Yellow
    exit 1
}

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version
    Write-Host "[CHECK] $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[CROSS] Python not found" -ForegroundColor Red
    exit 1
}

# Check if Streamlit is installed
Write-Host "Checking Streamlit..." -ForegroundColor Yellow
$streamlitCheck = py -m pip show streamlit 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] Streamlit not installed. Installing..." -ForegroundColor Yellow
    py -m pip install streamlit
    Write-Host "[CHECK] Streamlit installed" -ForegroundColor Green
} else {
    Write-Host "[CHECK] Streamlit already installed" -ForegroundColor Green
}

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "[CHECK] $dockerVersion" -ForegroundColor Green
    
    # Check if Docker Desktop is running
    $dockerPs = docker ps 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[CHECK] Docker Desktop is running" -ForegroundColor Green
    } else {
        Write-Host "[WARN] Docker Desktop is not running" -ForegroundColor Yellow
        Write-Host "  Please start Docker Desktop manually" -ForegroundColor Yellow
        $response = Read-Host "Continue anyway? (y/n)"
        if ($response -ne "y") {
            exit 0
        }
    }
} catch {
    Write-Host "[WARN] Docker not found (Milvus will not work)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Select what to launch:" -ForegroundColor Cyan
Write-Host "1. [WEB] Streamlit UI only (port 8501)" -ForegroundColor White
Write-Host "2. [API] FastAPI backend only (port 8000)" -ForegroundColor White
Write-Host "3. [START] Both (FastAPI + Streamlit)" -ForegroundColor White
Write-Host "4. [DOCKER] Start Milvus + FastAPI + Streamlit (Full Stack)" -ForegroundColor White
Write-Host "5. [TEST] Run tests" -ForegroundColor White
Write-Host "6. [REBUILD] Rebuild index only" -ForegroundColor White
Write-Host "0. [ERROR] Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter choice (0-6)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "[WEB] Launching Streamlit UI..." -ForegroundColor Green
        Write-Host "   URL: http://localhost:8501" -ForegroundColor Cyan
        Write-Host "   Note: Make sure FastAPI is running on port 8000" -ForegroundColor Yellow
        Write-Host ""
        streamlit run app_ui.py
    }
    "2" {
        Write-Host ""
        Write-Host "[API] Launching FastAPI backend..." -ForegroundColor Green
        Write-Host "   API URL: http://localhost:8000" -ForegroundColor Cyan
        Write-Host "   Docs: http://localhost:8000/docs" -ForegroundColor Cyan
        Write-Host ""
        uvicorn app.app:app --reload --port 8000
    }
    "3" {
        Write-Host ""
        Write-Host "[START] Launching FastAPI + Streamlit..." -ForegroundColor Green
        Write-Host ""
        Write-Host "Starting FastAPI in background..." -ForegroundColor Yellow
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "uvicorn app.app:app --reload --port 8000"
        Start-Sleep -Seconds 3
        
        Write-Host "Starting Streamlit UI..." -ForegroundColor Yellow
        Write-Host "   Streamlit: http://localhost:8501" -ForegroundColor Cyan
        Write-Host "   FastAPI: http://localhost:8000" -ForegroundColor Cyan
        Write-Host ""
        streamlit run app_ui.py
    }
    "4" {
        Write-Host ""
        Write-Host "[DOCKER] Launching Full Stack..." -ForegroundColor Green
        Write-Host ""
        
        # Start Milvus
        Write-Host "Starting Milvus..." -ForegroundColor Yellow
        docker compose up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[CHECK] Milvus started" -ForegroundColor Green
            Write-Host "  Waiting for Milvus to initialize (30 seconds)..." -ForegroundColor Yellow
            Start-Sleep -Seconds 30
        } else {
            Write-Host "[CROSS] Failed to start Milvus" -ForegroundColor Red
            Write-Host "  Make sure Docker Desktop is running" -ForegroundColor Yellow
            exit 1
        }
        
        # Start FastAPI
        Write-Host "Starting FastAPI..." -ForegroundColor Yellow
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "uvicorn app.app:app --reload --port 8000"
        Start-Sleep -Seconds 3
        
        # Start Streamlit
        Write-Host "Starting Streamlit UI..." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "[OK] Full stack is running!" -ForegroundColor Green
        Write-Host "   Streamlit: http://localhost:8501" -ForegroundColor Cyan
        Write-Host "   FastAPI: http://localhost:8000" -ForegroundColor Cyan
        Write-Host "   Milvus: localhost:19530" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "[TIP] Tip: Click 'Rebuild Index' in the Streamlit sidebar" -ForegroundColor Yellow
        Write-Host ""
        streamlit run app_ui.py
    }
    "5" {
        Write-Host ""
        Write-Host "[TEST] Running tests..." -ForegroundColor Green
        Write-Host ""
        py test_basic.py
    }
    "6" {
        Write-Host ""
        Write-Host "[REBUILD] Rebuilding index..." -ForegroundColor Green
        Write-Host ""
        py pipeline.py --index
        Write-Host ""
        Write-Host "[CHECK] Index rebuilt!" -ForegroundColor Green
    }
    "0" {
        Write-Host "Goodbye! " -ForegroundColor Cyan
        exit 0
    }
    default {
        Write-Host "[ERROR] Invalid choice" -ForegroundColor Red
        exit 1
    }
}
