#!/usr/bin/env bash
# Exit on error
set -o errexit

echo "=== Building PrimerScope for Production ==="

# 1. Install Backend dependencies
echo "[1/2] Installing backend Python packages..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# 2. Build Frontend
echo "[2/2] Installing frontend npm packages & building React SPA..."
cd frontend
npm install
npm run build
cd ..

echo "=== Build Completed Successfully! ==="
