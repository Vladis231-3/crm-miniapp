@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
node -e "const [major,minor]=process.versions.node.split('.').map(Number);process.exit(major>22 || (major===22 && minor>=12) ? 0 : 1)"
if errorlevel 1 goto failed
call npm ci --no-fund --no-audit
if errorlevel 1 goto failed
call npm start
if errorlevel 1 goto failed
popd
exit /b 0
:failed
echo Ошибка запуска. Проверьте Node.js 22.12 или новее, Python 3.12 и сообщения выше.
popd
exit /b 1
