#!/bin/bash
# PrimerScope - Mac Local Launch Script
cd "$(dirname "$0")"

echo "============================================================"
echo "  PrimerScope 起動ランチャー (Mac)"
echo "============================================================"
echo ""

# Check Python3 & Node
if ! command -v python3 &> /dev/null; then
    echo "[エラー] python3 が見つかりません。"
    read -p "Enterキーを押して終了..."
    exit 1
fi
if ! command -v npm &> /dev/null; then
    echo "[エラー] Node.js / npm が見つかりません。"
    read -p "Enterキーを押して終了..."
    exit 1
fi

# 1. Setup Backend venv
if [ ! -d "backend/.venv_mac" ]; then
    echo "[初回セットアップ] Backend仮想環境 (.venv_mac) を作成中..."
    python3 -m venv backend/.venv_mac
    source backend/.venv_mac/bin/activate
    pip install --upgrade pip
    pip install -r backend/requirements.txt
else
    source backend/.venv_mac/bin/activate
fi

# 2. Setup Frontend dependencies
if [ ! -d "frontend/node_modules" ]; then
    echo "[初回セットアップ] Frontend依存関係をインストール中..."
    (cd frontend && npm install)
fi

echo "バックエンド (FastAPI) と フロントエンド (Vite) を起動しています..."

# Start Backend
(cd backend && ../backend/.venv_mac/bin/uvicorn app.main:app --port 8000 --reload) &
BACKEND_PID=$!

# Start Frontend
(cd frontend && npm run dev) &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT

wait
