@echo off
setlocal
call "%~dp0native\electron\install-run.bat"
exit /b %errorlevel%
