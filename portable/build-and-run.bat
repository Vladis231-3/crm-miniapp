@echo off
setlocal
chcp 65001 >nul
python "%~dp0..\desktop\build.py" --portable
if errorlevel 1 exit /b 1
call "%~dp0start.bat"
exit /b %errorlevel%
