#!/usr/bin/env zsh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

echo "MindGear XW bootstrap"
echo "Project: $ROOT_DIR"

echo ""
echo "1) Installing backend dependencies"
python3 -m venv "$BACKEND_DIR/.venv"
"$BACKEND_DIR/.venv/bin/python" -m pip install --upgrade pip
"$BACKEND_DIR/.venv/bin/python" -m pip install -r "$BACKEND_DIR/requirements.txt"

echo ""
echo "2) Checking JavaScript package manager"
if command -v pnpm >/dev/null 2>&1; then
  PM="pnpm"
elif command -v npm >/dev/null 2>&1; then
  PM="npm"
else
  echo "No npm or pnpm found."
  echo "Install Node.js with npm from https://nodejs.org/ or install pnpm, then rerun this script."
  exit 1
fi

echo "Using package manager: $PM"
cd "$FRONTEND_DIR"
"$PM" install

echo ""
echo "Bootstrap complete."
echo "Backend:  cd $BACKEND_DIR && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000"
echo "Frontend: cd $FRONTEND_DIR && $PM run dev"
