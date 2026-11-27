@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-product.ps1" %*
set "result=%ERRORLEVEL%"
if not "%result%"=="0" (
  echo.
  echo Hooringsklar did not start. Read the error above; existing files were preserved.
  if not defined HORINGSKLAR_NO_PAUSE pause
)
exit /b %result%
