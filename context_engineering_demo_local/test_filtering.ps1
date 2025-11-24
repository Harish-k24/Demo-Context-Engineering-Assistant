# Test Metadata Filtering
# Activates conda environment and runs the test

Write-Host "🧪 Testing Metadata Filtering..." -ForegroundColor Cyan

# Initialize conda
& C:\Users\Harish-Kumar\anaconda3\Scripts\conda.exe init powershell 2>$null

# Activate environment and run test
& C:\Users\Harish-Kumar\anaconda3\Scripts\conda.exe run -n Harish-dev python test_metadata_filtering.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ Tests passed successfully!" -ForegroundColor Green
} else {
    Write-Host "`n❌ Tests failed!" -ForegroundColor Red
}
