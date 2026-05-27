$ErrorActionPreference = "Stop"

# 1. Create a Conversation
Write-Host "Creating Conversation..."
$conv = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/" -Method Post -ContentType "application/json" -Body '{"title": "Streaming Test"}'
Write-Host "Conversation ID: $($conv.id)"

# 2. Send Message and Verify Streaming
Write-Host "Sending Message (expecting stream)..."
$url = "http://127.0.0.1:8000/api/v1/conversations/$($conv.id)/messages"
$body = '{"role": "user", "content": "Hello AI"}'

# Use HttpClient for streaming support
$client = New-Object System.Net.Http.HttpClient
$content = New-Object System.Net.Http.StringContent($body, [System.Text.Encoding]::UTF8, "application/json")
$response = $client.PostAsync($url, $content).Result

if ($response.IsSuccessStatusCode) {
    $stream = $response.Content.ReadAsStreamAsync().Result
    $reader = New-Object System.IO.StreamReader($stream)
    $full_response = ""
    while (-not $reader.EndOfStream) {
        $chunk = $reader.ReadLine() # Mock LLM yields lines/words
        if ($chunk) {
            Write-Host -NoNewline "$chunk"
            $full_response += $chunk
        }
    }
    Write-Host "`nStream Complete."
} else {
    Write-Host "Error: $($response.StatusCode)"
    exit 1
}

# 3. Verify Persistence
Write-Host "Verifying Persistence..."
Start-Sleep -Seconds 1 # Wait for async save (though it awaits in generator, good to be safe)
$history = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/conversations/$($conv.id)" -Method Get

if ($history.Count -eq 2) {
    Write-Host "User Message: $($history[0].content)"
    Write-Host "AI Message: $($history[1].content)"
    Write-Host "VERIFICATION PASSED"
} else {
    Write-Host "VERIFICATION FAILED. Count: $($history.Count)"
    exit 1
}
