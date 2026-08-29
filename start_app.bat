@echo off
chcp 65001 > nul
title PrimerScope - 起動ランチャー (Windows)

echo ============================================================
echo   PrimerScope 起動ランチャー (Windows)
echo ============================================================
echo.

cd /d "%~dp0"

:: Check Backend venv
if not exist "backend\.venv_win\Scripts\python.exe" (
    echo [初回セットアップ] Backend仮想環境 (.venv_win) を作成しています...
    where py >nul 2>nul
    if %errorlevel% equ 0 (
        py -3 -m venv backend\.venv_win
    ) else (
        python -m venv backend\.venv_win
    )
    call backend\.venv_win\Scripts\activate.bat
    python -m pip install --upgrade pip
    pip install -r backend\requirements.txt
)

:: Check Frontend dependencies
if not exist "frontend\node_modules" (
    echo [初回セットアップ] Frontend依存関係をインストール中...
    cd frontend
    call npm install
    cd ..
)

echo アプリケーションを起動しています...
start "PrimerScope Backend" cmd /k "call backend\.venv_win\Scripts\activate.bat && cd backend && uvicorn app.main:app --port 8000 --reload"
start "PrimerScope Frontend" cmd /k "cd frontend && npm run dev"

echo ブラウザで http://localhost:5173 を開いてください。
pause
