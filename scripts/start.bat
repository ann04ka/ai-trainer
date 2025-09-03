@echo off
echo Запуск AI-тренажера...

docker-compose -f docker/docker-compose.yml up -d

if %errorlevel% neq 0 (
    echo ❌ Ошибка запуска сервисов
    pause
    exit /b 1
)

echo ✓ Сервисы запущены
echo.
echo Доступные адреса:
echo - Веб-интерфейс: http://localhost:3000  
echo - API: http://localhost:8000
echo - Langflow: http://localhost:7860
echo.
pause
