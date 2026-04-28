#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5500}"

is_port_in_use() {
  local port="$1"
  if command -v lsof >/dev/null 2>&1; then
    lsof -i :"$port" >/dev/null 2>&1
  else
    ss -ltn "( sport = :$port )" | rg -q ":$port"
  fi
}

cleanup() {
  if [[ -n "${BACKEND_PID:-}" ]]; then
    kill "$BACKEND_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${FRONTEND_PID:-}" ]]; then
    kill "$FRONTEND_PID" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

cd "$BACKEND_DIR"
if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -r requirements.txt >/dev/null

if is_port_in_use "$BACKEND_PORT"; then
  echo "检测到后端端口 ${BACKEND_PORT} 已占用，复用已有后端服务。"
else
  uvicorn app.main:app --reload --port "$BACKEND_PORT" &
  BACKEND_PID=$!
fi

cd "$FRONTEND_DIR"
if is_port_in_use "$FRONTEND_PORT"; then
  echo "检测到前端端口 ${FRONTEND_PORT} 已占用，复用已有前端服务。"
else
  python3 -m http.server "$FRONTEND_PORT" &
  FRONTEND_PID=$!
fi

echo "后端: http://127.0.0.1:${BACKEND_PORT}"
echo "前端: http://127.0.0.1:${FRONTEND_PORT}"
echo "按 Ctrl+C 可同时停止前后端。"

wait
