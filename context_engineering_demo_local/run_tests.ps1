# PowerShell script to run all unit tests
# Usage: .\run_tests.ps1 [-Verbose] [-Coverage] [-Specific TestName]

param(
    [switch]$Verbose,
    [switch]$Coverage,
    [string]$Specific = ""
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  UNIT TEST RUNNER" -ForegroundColor Cyan
Write-Host "  Context Engineering Assistant" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/3] Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "  [ERROR] Python is not installed" -ForegroundColor Red
    exit 1
}
Write-Host "  [OK] $pythonVersion" -ForegroundColor Green
Write-Host ""

# Check dependencies
Write-Host "[2/3] Checking test dependencies..." -ForegroundColor Yellow
$packages = @("sentence-transformers", "faiss-cpu", "numpy")
$missing = @()

foreach ($pkg in $packages) {
    $result = python -c "import $($pkg.Replace('-', '_'))" 2>&1
    if ($LASTEXITCODE -ne 0) {
        $missing += $pkg
    }
}

if ($missing.Count -gt 0) {
    Write-Host "  [WARNING] Missing packages: $($missing -join ', ')" -ForegroundColor Yellow
    Write-Host "  Installing missing packages..." -ForegroundColor Yellow
    pip install $missing
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  [ERROR] Failed to install packages" -ForegroundColor Red
        exit 1
    }
}
Write-Host "  [OK] All dependencies available" -ForegroundColor Green
Write-Host ""

# Run tests
Write-Host "[3/3] Running tests..." -ForegroundColor Yellow

$args = @()
if ($Verbose) {
    $args += "-v"
}

if ($Specific) {
    $args += $Specific
    Write-Host "  Running specific test: $Specific" -ForegroundColor Cyan
} else {
    Write-Host "  Running all tests..." -ForegroundColor Cyan
}

Write-Host ""

# Run with or without coverage
if ($Coverage) {
    Write-Host "  [INFO] Running with coverage analysis..." -ForegroundColor Cyan
    
    # Check if coverage is installed
    $coverageCheck = python -c "import coverage" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  Installing coverage..." -ForegroundColor Yellow
        pip install coverage
    }
    
    # Run with coverage
    python -m coverage run run_all_tests.py @args
    $testResult = $LASTEXITCODE
    
    Write-Host ""
    Write-Host "Coverage Report:" -ForegroundColor Cyan
    python -m coverage report
    
    Write-Host ""
    Write-Host "Generating HTML coverage report..." -ForegroundColor Cyan
    python -m coverage html
    Write-Host "  [OK] HTML report generated in htmlcov/index.html" -ForegroundColor Green
} else {
    python run_all_tests.py @args
    $testResult = $LASTEXITCODE
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

if ($testResult -eq 0) {
    Write-Host "  ALL TESTS PASSED ✓" -ForegroundColor Green
} else {
    Write-Host "  SOME TESTS FAILED ✗" -ForegroundColor Red
}

Write-Host "========================================" -ForegroundColor Cyan

exit $testResult
