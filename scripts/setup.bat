@echo off
chcp 1251 >nul

REM Перейдем в корень проекта
cd /d "%~dp0\.."

echo Установка AI-тренажера для развития soft-skills
echo ================================================

REM Проверка наличия Docker
docker version >nul 2>&1
if %errorlevel% neq 0 (
    echo ОШИБКА: Docker не установлен или не запущен
    echo Пожалуйста, установите Docker Desktop и перезапустите скрипт
    echo Скачать можно с: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

REM Проверка наличия Docker Compose
docker-compose version >nul 2>&1
if %errorlevel% neq 0 (
    echo ОШИБКА: Docker Compose не установлен
    echo Docker Compose обычно включен в Docker Desktop
    pause
    exit /b 1
)

echo ? Docker установлен и работает

REM Создание .env файла если его нет
if not exist .env (
    echo Создание конфигурационного файла .env...
    (
        echo AI_API_KEY=your_api_key_here
        echo SECRET_KEY=your_secret_key_here
    ) > .env
    echo.
    echo ВАЖНО: Отредактируйте файл .env и укажите:
    echo    - AI_API_KEY: ваш API ключ для DeepSeek или OpenAI
    echo    - SECRET_KEY: секретный ключ для JWT токенов (любая длинная строка)
    echo.
    echo Пример:
    echo AI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxx
    echo SECRET_KEY=supersecretkey123456789
    echo.
    pause
)

REM Проверка API ключа
findstr /c:"your_api_key_here" .env >nul
if %errorlevel% equ 0 (
    echo ВНИМАНИЕ: В файле .env указан тестовый API ключ
    echo Пожалуйста, укажите реальный ключ от DeepSeek или OpenAI
    echo.
    echo Получить ключ DeepSeek: https://platform.deepseek.com/
    echo Получить ключ OpenAI: https://platform.openai.com/
    echo.
    pause
)

echo Сборка Docker образов...
docker-compose -f docker\docker-compose.yml build
if %errorlevel% neq 0 (
    echo ОШИБКА: Не удалось собрать Docker образы
    pause
    exit /b 1
)

REM Генерация точных версий Python-зависимостей для langflow
echo Генерируем точные версии зависимостей…
cd langflow
pip install --no-cache-dir langflow grpcio-tools httpx python-dotenv
pip freeze > requirements.txt
cd ..

echo Docker образы успешно собраны
echo Запуск сервисов...
docker-compose -f docker\docker-compose.yml up -d
if %errorlevel% neq 0 (
    echo ОШИБКА: Не удалось запустить сервисы
    pause
    exit /b 1
)

echo ? Сервисы запущены
echo Ожидание инициализации сервисов...
timeout /t 30 /nobreak >nul

echo.
echo Установка завершена!
echo.
echo Сервисы доступны по адресам:
echo - Веб-интерфейс: http://localhost:3000
echo - API Backend: http://localhost:8000
echo - Langflow UI: http://localhost:7860
echo - База данных: localhost:5432
echo.
echo Тестовые данные для входа:
echo Email: admin@example.com
echo Пароль: admin123
echo.
echo Для остановки сервисов используйте: scripts\stop.bat
echo Для просмотра логов: docker-compose -f docker\docker-compose.yml logs
echo.

pause
