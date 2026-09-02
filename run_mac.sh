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

echo "起動モードを選択してください (5秒後に自動で 1 を起動):"
echo "  [1] React + FastAPI版 (通常版 / 推奨)"
echo "  [2] Streamlit版 (シンプル版)"
read -t 5 -p "選択 [1/2] (デフォルト: 1): " MODE || MODE=1
echo ""

if [ "$MODE" = "2" ]; then
    echo "=== Streamlit版 PrimerScope を起動中... ==="
    echo "ブラウザで http://localhost:8501 を開きます。"
    (sleep 2 && open http://localhost:8501) &
    backend/.venv_mac/bin/streamlit run streamlit_app.py --server.port 8501
    exit 0
fi

if ! command -v npm &> /dev/null; then
    echo "[エラー] Node.js / npm が見つかりません。React版の起動にはNode.jsが必要です。"
    echo "Streamlit版に切り替えて起動します..."
    (sleep 2 && open http://localhost:8501) &
    backend/.venv_mac/bin/streamlit run streamlit_app.py --server.port 8501
    exit 0
fi

# 2. Setup Frontend dependencies
if [ ! -d "frontend/node_modules" ]; then
    echo "[初回セットアップ] Frontend依存関係をインストール中..."
    (cd frontend && npm install)
fi

echo "バックエンド (FastAPI: port 8000) と フロントエンド (Vite: port 5173) を起動しています..."

# Start Backend
(cd backend && ../backend/.venv_mac/bin/uvicorn app.main:app --port 8000 --reload) &
BACKEND_PID=$!

# Start Frontend
(cd frontend && npm run dev) &
FRONTEND_PID=$!

# ブラウザを自動で開く
(sleep 3 && open http://localhost:5173) &

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT

wait
