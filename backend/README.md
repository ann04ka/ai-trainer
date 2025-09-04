# AI Trainer Backend

Рабочий бэкенд на FastAPI для системы AI Trainer.

## Структура проекта

```
backend/
├── app/
│   ├── main.py              # Основное приложение FastAPI
│   ├── database/
│   │   ├── connection.py    # Подключение к БД
│   │   └── models.py        # SQLAlchemy модели
│   ├── api/
│   │   ├── deps.py          # Зависимости FastAPI
│   │   ├── schemas.py       # Pydantic схемы
│   │   └── routes/          # API роуты
│   │       ├── auth.py      # Аутентификация
│   │       ├── admin.py     # Админ панель
│   │       ├── scenarios.py # Сценарии
│   │       └── training.py  # Тренировки
│   └── core/
│       ├── config.py        # Конфигурация
│       └── security.py      # Безопасность и JWT
├── requirements.txt         # Python зависимости
├── Dockerfile              # Docker образ
├── create_admin.py         # Скрипт создания админа
└── .env.example           # Пример переменных окружения
```

## Быстрый старт

### 1. Замена файлов

Скопируйте содержимое папки `backend_fixed` в папку `backend` вашего проекта, заменив все файлы.

### 2. Обновление docker-compose.yml

Убедитесь, что в `docker-compose.yml` для сервиса backend указан правильный Dockerfile:

```yaml
backend:
  build:
    context: ../backend
    dockerfile: Dockerfile
  container_name: ai_trainer_backend
  environment:
    DATABASE_URL: postgresql://ai_trainer_user:ai_trainer_password@postgres:5432/ai_trainer
    SECRET_KEY: ${SECRET_KEY:-your_secret_key_here}
    AI_API_KEY: ${AI_API_KEY:-your_api_key_here}
    AI_PROVIDER: deepseek
    AI_MODEL: deepseek-chat
  ports:
    - "8000:8000"
  depends_on:
    - postgres
  networks:
    - ai_trainer_network
  restart: unless-stopped
```

### 3. Запуск

```bash
# Из папки docker/
docker-compose down
docker-compose up -d --build
```

### 4. Создание администратора

```bash
# Выполните скрипт создания админа
docker-compose exec backend python create_admin.py
```

### 5. Проверка работы

```bash
# Проверка здоровья API
curl http://localhost:8000/health

# Тест логина администратора
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=admin123"
```

## API Endpoints

### Аутентификация (`/api/auth`)
- `POST /api/auth/register` - Регистрация пользователя
- `POST /api/auth/login` - Вход в систему
- `GET /api/auth/me` - Получение текущего пользователя
- `PUT /api/auth/me` - Обновление профиля

### Администрирование (`/api/admin`)
- `GET /api/admin/users` - Список всех пользователей
- `GET /api/admin/users/{user_id}` - Получение пользователя
- `PUT /api/admin/users/{user_id}/role` - Изменение роли
- `DELETE /api/admin/users/{user_id}` - Удаление пользователя
- `GET /api/admin/scenarios` - Все сценарии

### Сценарии (`/api/scenarios`)
- `GET /api/scenarios/` - Список сценариев
- `GET /api/scenarios/{scenario_id}` - Получение сценария
- `POST /api/scenarios/` - Создание сценария
- `PUT /api/scenarios/{scenario_id}` - Обновление сценария
- `DELETE /api/scenarios/{scenario_id}` - Удаление сценария

### Тренировки (`/api/training`)
- `GET /api/training/sessions` - Сессии тренировок
- `GET /api/training/sessions/{session_id}` - Получение сессии
- `POST /api/training/start` - Начало тренировки
- `PUT /api/training/sessions/{session_id}/complete` - Завершение
- `POST /api/training/chat/{session_id}` - Чат с ИИ

## Тестовые данные

**Администратор:**
- Email: admin@example.com
- Password: admin123

## Технические детали

- **FastAPI** 0.104.1
- **SQLAlchemy** 2.0.23 (синхронный режим)
- **PostgreSQL** через psycopg2-binary
- **JWT** аутентификация через python-jose
- **Bcrypt** хеширование паролей
- **Pydantic** v2 для валидации

## Логи и отладка

```bash
# Просмотр логов бэкенда
docker-compose logs -f backend

# Подключение к контейнеру
docker-compose exec backend bash

# Проверка БД
docker-compose exec postgres psql -U ai_trainer_user -d ai_trainer
```
