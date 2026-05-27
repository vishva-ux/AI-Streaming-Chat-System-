$ErrorActionPreference = "Stop"

Write-Host "1. Creating Conversation..."
$conv = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/" -Method Post -ContentType "application/json" -Body '{"title": "Test Chat"}'
Write-Host "Created: $($conv.id) - $($conv.title)"

Write-Host "2. Listing Conversations..."
$list = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/" -Method Get
Write-Host "Found $($list.Count) conversations."

Write-Host "3. Getting History (Should be empty)..."
$history = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/$($conv.id)" -Method Get
Write-Host "History Count: $($history.Count)"

if ($list.Count -ge 1) {
    Write-Host "VERIFICATION PASSED"
} else {
    Write-Host "VERIFICATION FAILED"
    exit 1
}
