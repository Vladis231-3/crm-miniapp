@echo off
setlocal
chcp 65001 >nul
set "ATMOSFERA_DESKTOP_ROOT=%~dp0."
set "SERVER=%~dp0app\atmosfera-backend"
if not exist "%SERVER%\atmosfera-backend.exe" goto missing
if not exist "%SERVER%\_internal\desktop-build.json" goto missing
if not exist "%SERVER%\_internal\frontend\dist\index.html" goto missing
"%SERVER%\atmosfera-backend.exe" --open-browser
exit /b %errorlevel%
:missing
echo Нет полной сборки. Запустите build-and-run.bat
exit /b 1
