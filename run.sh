#!/usr/bin/env bash
# Learn-main: FastAPI backend + Next.js production frontend
set -Eeuo pipefail

cd "$(dirname "$0")"

if [[ -z "${VIRTUAL_ENV:-}" ]]; then
    if [[ -d "venv" ]]; then
        source venv/bin/activate
    else
        echo "ERROR: venv/ missing and no virtual environment active." >&2
        exit 1
    fi
fi

BACK_PID=""
FRONT_PID=""

cleanup() {
    echo
    echo "Stopping Learn-main services..."

    if [[ -n "$FRONT_PID" ]]; then
        kill "$FRONT_PID" 2>/dev/null || true
    fi

    if [[ -n "$BACK_PID" ]]; then
        kill "$BACK_PID" 2>/dev/null || true
    fi

    wait 2>/dev/null || true
}

trap cleanup EXIT INT TERM

echo "Starting FastAPI backend on port 8000..."
(
    cd apps/api
    exec python -m uvicorn main:app --host 127.0.0.1 --port 8000
) &
BACK_PID=$!

echo "Waiting for backend..."
READY=0

for i in $(seq 1 30); do
    if curl -sf -o /dev/null -m 1 http://127.0.0.1:8000/docs; then
        READY=1
        break
    fi

    if ! kill -0 "$BACK_PID" 2>/dev/null; then
        echo "ERROR: FastAPI stopped during startup." >&2
        exit 1
    fi

    sleep 1
done

if [[ "$READY" -ne 1 ]]; then
    echo "ERROR: FastAPI did not become ready within 30 seconds." >&2
    exit 1
fi

echo "Backend is ready."

echo "Building Next.js production frontend..."
(
    cd apps/web
    npm run build
) || {
    echo "ERROR: Next.js production build failed." >&2
    exit 1
}

echo "Starting Next.js production frontend on port 3000..."
(
    cd apps/web
    exec npm run start
) &
FRONT_PID=$!

wait "$FRONT_PID"
