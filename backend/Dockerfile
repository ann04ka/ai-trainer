FROM python:3.11-slim

WORKDIR /app

# Устанавливаем системные зависимости для bcc и Brlapi
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      build-essential \
      python3-dev \
      libbcc-dev \
      libbrlapi-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements и обновляем pip
COPY requirements.txt .
RUN python -m pip install --upgrade pip

# Устанавливаем только те пакеты, которые доступны в PyPI
# Пропускаем bcc и Brlapi, т.к. они поставляются через системные библиотеки
RUN grep -Ev '^(bcc|Brlapi)==.*' requirements.txt > reqs_clean.txt && \
    pip install --no-cache-dir -r reqs_clean.txt

# Копируем приложение
COPY app ./app
COPY .env.example .env

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

