# PowerShell script to install test dependencies
# Usage: .\install_test_deps.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  TEST DEPENDENCY INSTALLER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Installing required packages for unit testing..." -ForegroundColor Yellow
Write-Host ""

$packages = @(
    "sentence-transformers",
    "faiss-cpu",
    "numpy"
)

foreach ($pkg in $packages) {
    Write-Host "Installing $pkg..." -ForegroundColor Cyan
    pip install $pkg
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  [ERROR] Failed to install $pkg" -ForegroundColor Red
        exit 1
    }
    Write-Host "  [OK] $pkg installed" -ForegroundColor Green
    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ALL DEPENDENCIES INSTALLED ✓" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "You can now run tests with:" -ForegroundColor Yellow
Write-Host "  .\run_tests.ps1" -ForegroundColor White
Write-Host "  python run_all_tests.py -v" -ForegroundColor White
