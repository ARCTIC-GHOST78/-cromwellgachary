param([switch]$PublicTunnel)

$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$pidFile = Join-Path $PSScriptRoot '.techworks-server.pid'
$logs = Join-Path $PSScriptRoot 'logs'

if (-not (Test-Path -LiteralPath $python)) { throw 'Python setup is missing. Run the project setup first.' }
if (-not (Test-Path -LiteralPath $server)) { throw 'server.py is missing.' }

if (Test-Path -LiteralPath $pidFile) {
    $oldId = [int](Get-Content -LiteralPath $pidFile -Raw)
    $oldProcess = Get-Process -Id $oldId -ErrorAction SilentlyContinue
    if ($oldProcess) {
        Write-Output "Techworks.Ke is already running (process $oldId) at http://127.0.0.1:8000"
        exit 0
    }
    Remove-Item -LiteralPath $pidFile -Force
}

New-Item -ItemType Directory -Path $logs -Force | Out-Null
$env:HOST = '127.0.0.1'
$env:PORT = '8000'
$env:TRUST_PROXY = if ($PublicTunnel) { '1' } else { '0' }
$env:SESSION_COOKIE_SECURE = if ($PublicTunnel) { '1' } else { '0' }

$process = Start-Process -FilePath $python -ArgumentList 'server.py' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $logs 'server.log') -RedirectStandardError (Join-Path $logs 'server-error.log')
Set-Content -LiteralPath $pidFile -Value $process.Id -Encoding ascii
Start-Sleep -Seconds 2
$process.Refresh()
if ($process.HasExited) {
    Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
    Get-Content -LiteralPath (Join-Path $logs 'server-error.log') -ErrorAction SilentlyContinue
    throw 'The website server stopped during startup. See logs\server-error.log.'
}
Write-Output "Techworks.Ke is running at http://127.0.0.1:8000"
