# Test Script - AI News Reel Generator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Testing AI News Reel Generator" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health Check
Write-Host "[Test 1] Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:5000/health" -Method GET
    Write-Host "[✓] Backend is healthy" -ForegroundColor Green
    Write-Host "    Status: $($health.status)" -ForegroundColor Gray
    Write-Host "    Service: $($health.service)" -ForegroundColor Gray
} catch {
    Write-Host "[✗] Backend health check failed!" -ForegroundColor Red
    Write-Host "    Make sure backend is running on port 5000" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Test 2: Generate Sample Reel
Write-Host "[Test 2] Generating Sample Reel..." -ForegroundColor Yellow
Write-Host "    This will take 1-2 minutes..." -ForegroundColor Gray

$testNews = "Breaking News: Revolutionary AI technology has transformed the video creation industry. Companies can now generate high-quality video content from text. This development is expected to revolutionize social media content creation."

$body = @{
    news_summary = $testNews
    num_scenes = 3
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:5000/api/generate_reel" -Method POST -Body $body -ContentType "application/json"
    $jobId = $response.job_id
    Write-Host "[✓] Job created: $jobId" -ForegroundColor Green
    Write-Host ""
    
    # Poll job status
    Write-Host "Monitoring progress..." -ForegroundColor Yellow
    $completed = $false
    $maxAttempts = 60  # 3 minutes max
    $attempts = 0
    
    while (-not $completed -and $attempts -lt $maxAttempts) {
        Start-Sleep -Seconds 3
        $attempts++
        
        try {
            $status = Invoke-RestMethod -Uri "http://localhost:5000/api/job_status/$jobId" -Method GET
            
            $progress = $status.progress
            $step = $status.current_step
            $jobStatus = $status.status
            
            Write-Host "`r[$progress%] $step" -NoNewline -ForegroundColor Cyan
            
            if ($jobStatus -eq "completed") {
                Write-Host ""
                Write-Host "[✓] Reel generation completed!" -ForegroundColor Green
                Write-Host "    Video URL: $($status.video_url)" -ForegroundColor Gray
                Write-Host "    Scenes: $($status.scenes.Count)" -ForegroundColor Gray
                $completed = $true
                
                # Save video URL
                $status.video_url | Out-File "test_video_url.txt"
                Write-Host "    Video URL saved to: test_video_url.txt" -ForegroundColor Gray
            } elseif ($jobStatus -eq "failed") {
                Write-Host ""
                Write-Host "[✗] Generation failed!" -ForegroundColor Red
                Write-Host "    Error: $($status.error)" -ForegroundColor Red
                exit 1
            }
        } catch {
            Write-Host ""
            Write-Host "[✗] Error checking job status: $_" -ForegroundColor Red
            exit 1
        }
    }
    
    if (-not $completed) {
        Write-Host ""
        Write-Host "[⚠] Generation timed out after 3 minutes" -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "[✗] Failed to create job: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  All Tests Completed!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "1. Open http://localhost:3000 in your browser" -ForegroundColor Gray
Write-Host "2. Click 'Load Sample' to test the UI" -ForegroundColor Gray
Write-Host "3. Review the generated video" -ForegroundColor Gray
Write-Host ""
