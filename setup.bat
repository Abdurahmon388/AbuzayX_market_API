@echo off
REM AbuzayX Market - one-command setup for Windows (cmd or double-click).
REM Creates a virtual environment, installs dependencies, sets up SQLite,
REM runs migrations, and offers to create an admin account.

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ======================
echo   AbuzayX Market 
echo ======================
echo.

REM --- 1. Virtual environment -------------------------------------------
if not exist "venv\Scripts\activate.bat" (
    echo [1/5] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo ERROR: Python was not found. Install Python 3.12+ from
        echo https://www.python.org/downloads/ and make sure to check
        echo "Add python.exe to PATH" during install, then run this
        echo script again.
        pause
        exit /b 1
    )
) else (
    echo [1/5] Virtual environment already exists, skipping.
)

call venv\Scripts\activate.bat

REM --- 2. Dependencies -------------------------------------------
echo [2/5] Installing dependencies (this can take a minute)...
python -m pip install --upgrade pip >nul
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: pip install failed. Check the messages above.
    pause
    exit /b 1
)

REM --- 3. .env file -------------------------------------------
if not exist ".env" (
    echo [3/5] Creating .env from .env.example ^(SQLite, no setup needed^)...
    copy /y .env.example .env >nul
) else (
    echo [3/5] .env already exists, leaving it as-is.
)

REM --- 4. Migrations -------------------------------------------
echo [4/5] Running database migrations...
python manage.py migrate
if errorlevel 1 (
    echo.
    echo ERROR: migrate failed. Check the messages above.
    pause
    exit /b 1
)

REM --- 5. Superuser (optional) -------------------------------------------
echo [5/5] Admin account setup.
set /p CREATE_SUPERUSER="Create an admin account now? (y/n): "
if /i "%CREATE_SUPERUSER%"=="y" (
    python manage.py createsuperuser
)

echo.
echo ===============================================
echo   Setup complete! Starting the server...
echo   API root:    http://127.0.0.1:8000/api/
echo   Swagger UI:  http://127.0.0.1:8000/api/docs/
echo   Admin panel: http://127.0.0.1:8000/admin/
echo   Press CTRL+C to stop the server.
echo ===============================================
echo.
python manage.py runserver

endlocal
