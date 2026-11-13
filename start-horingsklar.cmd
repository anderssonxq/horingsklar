@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Project environment missing. Create it with: py -3.12 -m venv .venv
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 -m horingsklar.product_web %*
