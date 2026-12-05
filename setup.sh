#!/usr/bin/env bash
# AbuzayX Market - one-command setup for Linux/macOS.
# Creates a virtual environment, installs dependencies, sets up SQLite,
# runs migrations, and offers to create an admin account.
set -e
cd "$(dirname "$0")"

echo "==============================================="
echo "  AbuzayX Market - Linux/macOS setup"
echo "==============================================="
echo

PYTHON_BIN="python3"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    PYTHON_BIN="python"
fi
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "ERROR: Python 3.12+ was not found on PATH."
    echo "Install it from https://www.python.org/downloads/ and try again."
    exit 1
fi

# --- 1. Virtual environment -------------------------------------------
if [ ! -f "venv/bin/activate" ]; then
    echo "[1/5] Creating virtual environment..."
    "$PYTHON_BIN" -m venv venv
else
    echo "[1/5] Virtual environment already exists, skipping."
fi

# shellcheck disable=SC1091
source venv/bin/activate

# --- 2. Dependencies -------------------------------------------
echo "[2/5] Installing dependencies (this can take a minute)..."
pip install --upgrade pip >/dev/null
pip install -r requirements.txt

# --- 3. .env file -------------------------------------------
if [ ! -f ".env" ]; then
    echo "[3/5] Creating .env from .env.example (SQLite, no setup needed)..."
    cp .env.example .env
else
    echo "[3/5] .env already exists, leaving it as-is."
fi

# --- 4. Migrations -------------------------------------------
echo "[4/5] Running database migrations..."
python manage.py migrate

# --- 5. Superuser (optional) -------------------------------------------
echo "[5/5] Admin account setup."
read -r -p "Create an admin account now? (y/n): " CREATE_SUPERUSER
if [[ "$CREATE_SUPERUSER" =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

echo
echo "==============================================="
echo "  Setup complete! Starting the server..."
echo "  API root:    http://127.0.0.1:8000/api/"
echo "  Swagger UI:  http://127.0.0.1:8000/api/docs/"
echo "  Admin panel: http://127.0.0.1:8000/admin/"
echo "  Press CTRL+C to stop the server."
echo "==============================================="
echo
python manage.py runserver
