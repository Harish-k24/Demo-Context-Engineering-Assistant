# Setup Ollama for Context Engineering Assistant
# This script helps you set up Ollama (local LLM) as an alternative to OpenAI

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  OLLAMA SETUP GUIDE" -ForegroundColor Cyan
Write-Host "  Local LLM for Context Engineering" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if Ollama is installed
Write-Host "[1/3] Checking for Ollama installation..." -ForegroundColor Yellow
$ollamaInstalled = Get-Command ollama -ErrorAction SilentlyContinue

if ($ollamaInstalled) {
    Write-Host "  [OK] Ollama is installed" -ForegroundColor Green
} else {
    Write-Host "  [NOT FOUND] Ollama is not installed" -ForegroundColor Red
    Write-Host "`nTo install Ollama:" -ForegroundColor Yellow
    Write-Host "  1. Visit: https://ollama.ai/download" -ForegroundColor White
    Write-Host "  2. Download and install Ollama for Windows" -ForegroundColor White
    Write-Host "  3. Run this script again" -ForegroundColor White
    Write-Host "`nPress any key to open the download page..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    Start-Process "https://ollama.ai/download"
    exit 0
}

# Check if Ollama is running
Write-Host "`n[2/3] Checking if Ollama service is running..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
    Write-Host "  [OK] Ollama service is running" -ForegroundColor Green
} catch {
    Write-Host "  [WARNING] Ollama service is not running" -ForegroundColor Yellow
    Write-Host "`nStarting Ollama service..." -ForegroundColor Yellow
    
    # Start Ollama in background
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "ollama serve"
    Start-Sleep -Seconds 3
    
    # Check again
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop
        Write-Host "  [OK] Ollama service started successfully" -ForegroundColor Green
    } catch {
        Write-Host "  [ERROR] Could not start Ollama service" -ForegroundColor Red
        Write-Host "  Please run 'ollama serve' manually in a separate terminal" -ForegroundColor Yellow
        exit 1
    }
}

# Recommend and pull a model
Write-Host "`n[3/3] Setting up AI model..." -ForegroundColor Yellow

Write-Host "`nRecommended models for this project:" -ForegroundColor Cyan
Write-Host "  1. llama3.2 (3B) - Fast, good quality (2GB)" -ForegroundColor White
Write-Host "  2. phi3 (3.8B) - Balanced performance (2.3GB)" -ForegroundColor White
Write-Host "  3. mistral (7B) - Higher quality (4.1GB)" -ForegroundColor White
Write-Host "  4. llama3.1 (8B) - Best quality (4.7GB)" -ForegroundColor White

Write-Host "`nWhich model would you like to use? (1-4, default=1): " -NoNewline -ForegroundColor Yellow
$choice = Read-Host

$modelName = switch ($choice) {
    "2" { "phi3" }
    "3" { "mistral" }
    "4" { "llama3.1" }
    default { "llama3.2" }
}

Write-Host "`nPulling model: $modelName..." -ForegroundColor Yellow
Write-Host "This may take a few minutes depending on your internet speed..." -ForegroundColor DarkGray

try {
    ollama pull $modelName
    Write-Host "`n  [OK] Model '$modelName' downloaded successfully!" -ForegroundColor Green
} catch {
    Write-Host "`n  [ERROR] Failed to download model" -ForegroundColor Red
    Write-Host "  Try running manually: ollama pull $modelName" -ForegroundColor Yellow
    exit 1
}

# Test the model
Write-Host "`n[OPTIONAL] Testing model..." -ForegroundColor Yellow
Write-Host "Asking: 'What is machine learning in one sentence?'" -ForegroundColor DarkGray

try {
    $testResult = ollama run $modelName "What is machine learning in one sentence?" --verbose=false
    Write-Host "`nModel response:" -ForegroundColor Cyan
    Write-Host $testResult -ForegroundColor White
    Write-Host "`n  [OK] Model is working!" -ForegroundColor Green
} catch {
    Write-Host "`n  [WARNING] Could not test model" -ForegroundColor Yellow
}

# Final instructions
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "Ollama is ready to use!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "  1. Keep the Ollama service running (don't close that window)" -ForegroundColor White
Write-Host "  2. Run your Context Engineering Assistant: .\start_all.ps1" -ForegroundColor White
Write-Host "  3. The system will automatically use Ollama for AI-powered answers" -ForegroundColor White

Write-Host "`nConfiguration:" -ForegroundColor Yellow
Write-Host "  Model: $modelName" -ForegroundColor White
Write-Host "  Endpoint: http://localhost:11434" -ForegroundColor White
Write-Host "  Status: Running" -ForegroundColor Green

Write-Host "`nTo use a different model later:" -ForegroundColor DarkGray
Write-Host "  Set in .env file: OLLAMA_MODEL=$modelName" -ForegroundColor DarkGray

Write-Host "`nPress any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
