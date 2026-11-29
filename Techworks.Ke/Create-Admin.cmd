@echo off
title Techworks.Ke - Admin Setup
cd /d "%~dp0"
echo.
echo TECHWORKS.KE ADMIN SETUP
echo Follow the questions in this window. Password typing is hidden.
echo To reset an existing account, enter its current sign-in email.
echo.
".venv\Scripts\python.exe" -m flask --app app create-admin
if errorlevel 1 echo.
echo.
echo Setup finished. Press any key to close this window.
pause >nul
