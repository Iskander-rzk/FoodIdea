# Food Idea Mobile

Клиент на Qt 6.12.1, Qt Quick и C++17. Работает автономно. Для запуска не нужны FastAPI и PostgreSQL.

## Запуск в Linux из VS Code

Распакуй папку `mobile` в корень FoodIdea рядом с `backend`. Понадобятся Qt 6.12.1 Desktop GCC 64-bit с Qt Quick и Qt Quick Controls, компилятор C++17, CMake 3.22 или новее и Ninja.

Открой терминал в корне FoodIdea и выполни команды. Если Qt установлен в другом месте, поправь путь в первой команде.

```bash
"$HOME/Qt/6.12.1/gcc_64/bin/qt-cmake" -S mobile -B mobile/build -G Ninja
cmake --build mobile/build
./mobile/build/FoodIdeaMobile
```

После изменения исходников достаточно повторить последние две команды. Папка `build/` добавлена в локальный `.gitignore`.

## Android

Для сборки на телефоне нужен отдельный комплект Qt 6.12.1 для Android, а также JDK, Android SDK и NDK. Для Android используй отдельный каталог сборки. Идентификатор приложения — `ru.iskander.foodidea`.

## Профиль
Запусти fastapi dev app/main.py из backend. По умолчанию используется http://127.0.0.1:8000. Для удалённого API используй FOODIDEA_API_URL с адресом HTTPS.
При запуске без профиля показан вход. После регистрации выполняется вход и запрос GET /users/me.
Сохраняется только ник для локального режима. Токены живут в памяти процесса. Выход удаляет локальное имя и при наличии refresh token пытается выполнить POST /auth/logout. Локальные рецепты и настройки общие для устройства.
