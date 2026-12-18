# Build the Prelegal image and run it at http://localhost:8000.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

docker build -t prelegal .
docker rm -f prelegal 2>$null | Out-Null

$envArgs = @()
if (Test-Path .env) { $envArgs = @("--env-file", ".env") }
docker run -d --name prelegal -p 8000:8000 @envArgs prelegal | Out-Null

Write-Host "Prelegal is running at http://localhost:8000"
