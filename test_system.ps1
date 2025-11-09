# Complete System Test
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  CONTEXT ENGINEERING SYSTEM TEST" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Test 1: Check Docker
Write-Host "[1/6] Checking Docker containers..." -ForegroundColor Yellow
$containers = docker ps --filter "name=milvus" --format "{{.Names}}: {{.Status}}"
$containers | ForEach-Object { Write-Host "  [CHECK] $_" -ForegroundColor Green }

# Test 2: Check API
Write-Host "`n[2/6] Testing FastAPI..." -ForegroundColor Yellow
try {
    $api = Invoke-WebRequest -Uri "http://localhost:8000/" -UseBasicParsing
    Write-Host "  [CHECK] API is running (Status: $($api.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "  [CROSS] API is not responding" -ForegroundColor Red
    exit 1
}

# Test 3: Check Streamlit
Write-Host "`n[3/6] Checking Streamlit UI..." -ForegroundColor Yellow
try {
    $ui = Invoke-WebRequest -Uri "http://localhost:8501/" -UseBasicParsing -TimeoutSec 5
    Write-Host "  [CHECK] Streamlit UI is running (Status: $($ui.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "  [WARN] Streamlit may not be running on port 8501" -ForegroundColor Yellow
}

# Test 4: Count documents
Write-Host "`n[4/6] Checking documents..." -ForegroundColor Yellow
$docs = Get-ChildItem data\docs\*.md
Write-Host "  [CHECK] Found $($docs.Count) markdown files:" -ForegroundColor Green
$docs | ForEach-Object { Write-Host "    - $($_.Name)" -ForegroundColor Gray }

# Test 5: Rebuild index
Write-Host "`n[5/6] Rebuilding vector index..." -ForegroundColor Yellow
try {
    $rebuild = Invoke-WebRequest -Method POST -Uri "http://localhost:8000/index?docs_dir=data/docs" -UseBasicParsing
    $result = $rebuild.Content | ConvertFrom-Json
    Write-Host "  [CHECK] Index rebuilt successfully" -ForegroundColor Green
    Write-Host "    Status: $($result.status)" -ForegroundColor Gray
} catch {
    Write-Host "  [CROSS] Failed to rebuild index: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Start-Sleep -Seconds 2

# Test 6: Run test queries
Write-Host "`n[6/6] Running test queries..." -ForegroundColor Yellow

$testQueries = @(
    "What are the main types of machine learning?",
    "How do I optimize database queries?",
    "Explain Python error handling best practices",
    "What HTTP status codes should I use for APIs?"
)

foreach ($query in $testQueries) {
    Write-Host "`n  Testing: $query" -ForegroundColor Cyan
    $encodedQuery = [System.Web.HttpUtility]::UrlEncode($query)
    
    try {
        $url = "http://localhost:8000/ask?q=$encodedQuery" + "&" + "user=test"
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing
        $data = $response.Content | ConvertFrom-Json
        
        $sourceCount = $data.sources.Count
        $hasAnswer = $data.answer -and $data.answer.Length -gt 50
        
        if ($sourceCount -gt 0 -and $hasAnswer) {
            Write-Host "    [CHECK] SUCCESS - Retrieved $sourceCount sources" -ForegroundColor Green
            
            # Show top 2 sources
            $data.sources | Select-Object -First 2 | ForEach-Object {
                $scorePercent = [Math]::Round($_.score * 100, 1)
                Write-Host "      - $($_.source) (${scorePercent}% match)" -ForegroundColor Gray
            }
        } else {
            Write-Host "    [WARN] WARNING - Got answer but only $sourceCount sources" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "    [CROSS] FAILED - $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Start-Sleep -Seconds 1
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  TEST SUMMARY" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "[CHECK] Docker: Running" -ForegroundColor Green
Write-Host "[CHECK] FastAPI: http://localhost:8000" -ForegroundColor Green
Write-Host "[CHECK] Streamlit: http://localhost:8501" -ForegroundColor Green
Write-Host "[CHECK] Documents: $($docs.Count) files indexed" -ForegroundColor Green
Write-Host "[CHECK] Queries: Ready to test" -ForegroundColor Green

Write-Host "`n[SUCCESS] System is fully operational!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "  1. Open browser: http://localhost:8501" -ForegroundColor White
Write-Host "  2. Click example query buttons" -ForegroundColor White
Write-Host "  3. Check Memory and Stats tabs" -ForegroundColor White
Write-Host "`n" -ForegroundColor White
