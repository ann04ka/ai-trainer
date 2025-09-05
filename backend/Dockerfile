FROM python:3.11-slim

WORKDIR /app

# Скопировать новый файл зависимостей
COPY requirements.web.txt .

# Обновить pip и установить только веб-зависимости
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.web.txt

# Скопировать исходники приложения
COPY app ./app
COPY .env.example .env

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
