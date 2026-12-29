@echo off
setlocal
set "PROJECT_ROOT=%~dp0.."
if not exist "%PROJECT_ROOT%\runtime" mkdir "%PROJECT_ROOT%\runtime"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-bot-polling.ps1" 1>> "%PROJECT_ROOT%\runtime\bot_polling.out.log" 2>> "%PROJECT_ROOT%\runtime\bot_polling.err.log"
exit /b %errorlevel%
