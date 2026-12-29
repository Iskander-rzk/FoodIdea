#!/bin/bash

set -e

cd "$(dirname "$0")"

ROOT_DIR="$(pwd)"
QT_DIR="$HOME/Qt/6.12.1/gcc_64"

echo "Запуск FastAPI..."

cd "$ROOT_DIR/backend"

source .venv/bin/activate

if curl -s http://127.0.0.1:8000/health > /dev/null; then
    echo "Порт 8000 уже занят. Остановите предыдущий сервер."
    exit 1
fi

python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &

BACKEND_PID=$!

cleanup() {
    echo "Остановка FastAPI..."
    kill "$BACKEND_PID" 2>/dev/null || true
    wait "$BACKEND_PID" 2>/dev/null || true
}

trap cleanup EXIT
trap 'exit 130' INT TERM

echo "Ожидание запуска сервера..."

for i in {1..30}; do
    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo "Ошибка запуска FastAPI"
        exit 1
    fi

    if curl -sf http://127.0.0.1:8000/health > /dev/null; then
        echo "FastAPI успешно запущен"
        break
    fi

    sleep 1
done

if ! curl -sf http://127.0.0.1:8000/health > /dev/null; then
    echo "Сервер не отвечает"
    exit 1
fi

cd "$ROOT_DIR"

echo "Сборка мобильного приложения..."

"$QT_DIR/bin/qt-cmake" \
    -S mobile \
    -B mobile/build \
    -G Ninja

cmake --build mobile/build --parallel 4

echo "Запуск FoodIdea..."

./mobile/build/FoodIdeaMobile