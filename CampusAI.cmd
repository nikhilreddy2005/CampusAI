@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if /i "%~1"=="research" goto research
if not exist "%PY%" goto setup
if not exist ".local\starter.sqlite3" goto setup
goto demo
:setup
echo Setting up the fictional demo. First setup requires internet access.
python scripts\setup_local.py --engine extractive
if errorlevel 1 goto failed
:demo
"%PY%" scripts\run_local.py --engine extractive --corpus starter
if errorlevel 1 goto failed
exit /b 0
:research
if not exist "%PY%" goto researchsetup
if not exist ".local\research.sqlite3" goto researchsetup
"%PY%" scripts\run_local.py --engine hybrid --corpus research
if errorlevel 1 goto failed
exit /b 0
:researchsetup
echo Install and start Ollama, then run this command from the project directory
echo python scripts\setup_local.py --engine hybrid --corpus research
:failed
echo Check the error above. For setup instructions see docs\portfolio.md
pause
exit /b 1
