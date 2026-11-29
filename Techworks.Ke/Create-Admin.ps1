$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Python setup is missing.' }
Push-Location $PSScriptRoot
try {
    & $python -m flask --app app create-admin
    if ($LASTEXITCODE -ne 0) { throw 'Administrator setup did not complete.' }
}
finally {
    Pop-Location
}
