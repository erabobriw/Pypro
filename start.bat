@echo off
cd /d "%~dp0"
set "PY="
where py >nul 2>&1
if %errorlevel%==0 (
  py -3.12 -c "import sys" >nul 2>&1 && set "PY=py -3.12"
)
if not defined PY (
  where py >nul 2>&1
  if %errorlevel%==0 (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info>=(3,12) else 1)" >nul 2>&1 && set "PY=py -3"
  )
)
if not defined PY (
  where python >nul 2>&1
  if %errorlevel%==0 (
    python -c "import sys; raise SystemExit(0 if sys.version_info>=(3,12) else 1)" >nul 2>&1 && set "PY=python"
  )
)
if not defined PY (
  echo Python 3.12 is required.
  echo Install it from https://www.python.org/downloads/
  echo Tick "Add python.exe to PATH" during setup.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  if errorlevel 1 (
    echo Could not create the virtual environment.
    pause
    exit /b 1
  )
)
call ".venv\Scripts\activate"
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install dependencies.
  pause
  exit /b 1
)
python manage.py migrate
if errorlevel 1 (
  echo Could not prepare the database.
  pause
  exit /b 1
)
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000/"
python manage.py runserver 127.0.0.1:8000
