@echo off
chcp 1251 >nul
echo Остановка AI-тренажера...

docker-compose -f docker/docker-compose.yml down

echo ? Сервисы остановлены
pause
