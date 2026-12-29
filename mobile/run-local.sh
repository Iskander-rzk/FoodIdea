#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
"${QT_DIR:-$HOME/Qt/6.12.1/gcc_64}/bin/qt-cmake" -S . -B build -G Ninja
cmake --build build --parallel 4
exec ./build/FoodIdeaMobile
