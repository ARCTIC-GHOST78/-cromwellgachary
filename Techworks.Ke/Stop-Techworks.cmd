@echo off
setlocal
set "ROOT=%~dp0"
powershell.exe -NoProfile -Command "$r='%ROOT%'; $f=$r+'.techworks-server.pid'; if(Test-Path $f){$id=[int](Get-Content $f); $p=Get-Process -Id $id -ErrorAction SilentlyContinue; if($p -and $p.Path -and ([IO.Path]::GetFullPath($p.Path) -ne [IO.Path]::GetFullPath($r+'.venv\Scripts\python.exe'))){throw 'Recorded process does not match the website server.'}; if($p){Stop-Process -Id $id -Force}; Remove-Item -LiteralPath $f -Force; Write-Output 'Website server stopped.'} else {Write-Output 'No website server is recorded.'}"
endlocal
