# Food Idea Mobile

Клиент на Qt 6.12.1, Qt Quick и C++17. Работает автономно. Для запуска не нужны FastAPI и PostgreSQL.

## Запуск в Linux из VS Code

Распакуй папку `food_idea_mobile` в корень FoodIdea рядом с `backend`. Понадобятся Qt 6.12.1 Desktop GCC 64-bit с Qt Quick и Qt Quick Controls, компилятор C++17, CMake 3.22 или новее и Ninja.

Открой терминал в корне FoodIdea и выполни команды. Если Qt установлен в другом месте, поправь путь в первой команде.

```bash
"$HOME/Qt/6.12.1/gcc_64/bin/qt-cmake" -S food_idea_mobile -B food_idea_mobile/build -G Ninja
cmake --build food_idea_mobile/build
./food_idea_mobile/build/FoodIdeaMobile
```

После изменения исходников достаточно повторить последние две команды. Папка `build/` добавлена в локальный `.gitignore`.

## Android

Для сборки на телефоне нужен отдельный комплект Qt 6.12.1 для Android, а также JDK, Android SDK и NDK. Для Android используй отдельный каталог сборки. Идентификатор приложения — `ru.iskander.foodidea`.
