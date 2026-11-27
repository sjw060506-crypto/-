@echo off
setlocal
cd /d "%~dp0"
set "ledger_python="
where py >nul 2>nul && set "ledger_python=py"
if defined ledger_python (
    py -3 -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>nul
    if errorlevel 1 set "ledger_python="
)
if defined ledger_python (
    py -3 webapp.py --port 0 %*
    exit /b
)
set "ledger_runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%ledger_runtime%" (
    "%ledger_runtime%" webapp.py --port 0 %*
    exit /b
)
where python >nul 2>nul
if not errorlevel 1 (
    python -c "import sys;sys.exit(sys.version_info < (3,10))" >nul 2>nul
    if not errorlevel 1 (
        python webapp.py --port 0 %*
        exit /b
    )
)
echo Install Python 3.10 or later and then open this file again.
pause
