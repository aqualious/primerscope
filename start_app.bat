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

echo 起動モードを選択してください:
echo   [1] React + FastAPI版 (通常版 / 推奨)
echo   [2] Streamlit版 (シンプル版)
set /p MODE="選択 [1/2] (デフォルト: 1): "
if "%MODE%"=="" set MODE=1

if "%MODE%"=="2" (
    echo Streamlit版を起動しています...
    start "" http://localhost:8501
    call backend\.venv_win\Scripts\activate.bat
    streamlit run streamlit_app.py --server.port 8501
    exit /b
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

timeout /t 3 > nul
start "" http://localhost:5173

echo 起動しました。
pause
