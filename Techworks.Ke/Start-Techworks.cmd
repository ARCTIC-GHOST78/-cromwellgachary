@echo off
setlocal
set "ROOT=%~dp0"
if not exist "%ROOT%logs" mkdir "%ROOT%logs"
set "HOST=127.0.0.1"
set "PORT=8000"
if not defined TRUST_PROXY set "TRUST_PROXY=0"
if not defined SESSION_COOKIE_SECURE set "SESSION_COOKIE_SECURE=0"
powershell.exe -NoProfile -Command "$r='%ROOT%'; $f=$r+'.techworks-server.pid'; $python=[IO.Path]::GetFullPath($r+'.venv\Scripts\python.exe'); if(Test-Path $f){$id=[int](Get-Content $f); $old=Get-Process -Id $id -ErrorAction SilentlyContinue; if($old -and $old.Path -and ([IO.Path]::GetFullPath($old.Path) -eq $python)){Write-Output 'Techworks.Ke is already running.'; exit 0}; Remove-Item -LiteralPath $f -Force}; $p=Start-Process -FilePath $python -ArgumentList 'server.py' -WorkingDirectory $r -WindowStyle Hidden -PassThru -RedirectStandardOutput ($r+'logs\server.log') -RedirectStandardError ($r+'logs\server-error.log'); Set-Content -LiteralPath $f -Value $p.Id -Encoding ascii; Start-Sleep -Seconds 2; $p.Refresh(); if($p.HasExited){Get-Content ($r+'logs\server-error.log'); exit 1}; Write-Output 'Techworks.Ke is running at http://127.0.0.1:8000'"
if errorlevel 1 pause
endlocal
