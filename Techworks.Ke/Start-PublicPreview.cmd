@echo off
cd /d "%~dp0"
set "TRUST_PROXY=1"
set "SESSION_COOKIE_SECURE=1"
if exist ".techworks-server.pid" call Stop-Techworks.cmd
call Start-Techworks.cmd
if errorlevel 1 exit /b 1
echo.
echo Starting your temporary public link. Keep this window open.
echo When the link appears, open it on your phone using mobile data or another Wi-Fi network.
echo Press Ctrl+C to stop the tunnel.
echo.
ssh -o StrictHostKeyChecking=yes -o VerifyHostKeyDNS=no -o UserKnownHostsFile=%~sdp0logs\ssh_known_hosts -o PubkeyAuthentication=no -o PasswordAuthentication=no -R 80:127.0.0.1:8000 nokey@localhost.run
if errorlevel 1 echo The tunnel could not connect. Check your internet connection and try again.
pause
