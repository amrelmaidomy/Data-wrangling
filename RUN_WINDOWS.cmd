@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if exist ".venv\Scripts\python.exe" goto run
py -3.11 -m venv .venv || py -3.12 -m venv .venv || python -m venv .venv || goto fail
:run
if exist ".venv\installed.ok" goto pipeline
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
echo installed > ".venv\installed.ok"
:pipeline
".venv\Scripts\python.exe" src\pipeline.py || goto fail
start "" "%CD%\reports\figures"
pause
exit /b 0
:fail
echo Setup or pipeline failed. Check the error above.
pause
exit /b 1
