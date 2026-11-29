$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$pidFile = Join-Path $PSScriptRoot '.techworks-server.pid'
if (-not (Test-Path -LiteralPath $pidFile)) {
    Write-Output 'No Techworks.Ke server process is recorded.'
    exit 0
}
$processId = [int](Get-Content -LiteralPath $pidFile -Raw)
$process = Get-Process -Id $processId -ErrorAction SilentlyContinue
if ($process) {
    if ($process.Path -and ([IO.Path]::GetFullPath($process.Path) -ne [IO.Path]::GetFullPath($python))) {
        throw 'The recorded process does not match the Techworks.Ke Python server; stopping was cancelled.'
    }
    Stop-Process -Id $processId -Force
}
Remove-Item -LiteralPath $pidFile -Force
Write-Output 'Techworks.Ke server stopped.'
