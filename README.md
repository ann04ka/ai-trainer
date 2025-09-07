"# f1x5t1"

# AI-тренажер для развития soft-skills

Система диалоговых тренировок с использованием искусственного интеллекта для развития навыков коммуникации и soft-skills сотрудников.

## Технологический стек

- **Backend**: FastAPI, PostgreSQL, SQLAlchemy
- **Frontend**: React, React Router
- **AI Engine**: Langflow \+ DeepSeek/OpenAI API
- **Контейнеризация**: Docker, Docker Compose
- **База данных**: PostgreSQL

## Быстрый старт

### Требования

- Docker Desktop
- Windows 10/11
- 4 GB свободной оперативной памяти
- API ключ от DeepSeek или OpenAI

### Установка

1. **Скачайте проект** и распакуйте архив

2. **Получите API ключ**:

   - DeepSeek: <https://platform.deepseek.com/>
   - OpenAI: <https://platform.openai.com/>

3. **Запустите установку**:

   ```bash
   User>cd f1x5t1\docker
   User\f1x5t1\docker>docker-compose up --build
   ```

4. **Отредактируйте файл .env**:

   ```
   AI_API_KEY=ваш_api_ключ
   SECRET_KEY=любая_длинная_строка
   ```

5. **Откройте веб-интерфейс**: <http://localhost:3000>

### Тестовые данные для входа

- **Email**: [admin@example.com](mailto:admin@example.com)
- **Пароль**: admin123

## Использование

### Для администраторов

1. Войдите с правами администратора
2. Создайте сценарии тренировок в разделе "Сценарии"
3. Добавьте вопросы к сценариям
4. Просматривайте статистику в дашборде

### Для пользователей

1. Войдите в систему
2. Выберите доступный сценарий тренировки
3. Проходите диалоговую тренировку
4. Получайте оценку и рекомендации

## Архитектура системы

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React UI      │    │   FastAPI       │    │   PostgreSQL    │
│   (Frontend)    │◄──►│   (Backend)     │◄──►│   (Database)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Langflow      │◄──►│   DeepSeek/     │
                       │   (AI Engine)   │    │   OpenAI API    │
                       └─────────────────┘    └─────────────────┘
```

## Конфигурация AI-модели

### Настройка DeepSeek

1. Зарегистрируйтесь на <https://platform.deepseek.com/>

2. Создайте API ключ

3. Укажите в .env:

   ```
   AI_PROVIDER=deepseek
   AI_API_KEY=sk-xxxxxxxxxx
   AI_MODEL=deepseek-chat
   ```

### Настройка OpenAI

1. Зарегистрируйтесь на <https://platform.openai.com/>

2. Создайте API ключ

3. Укажите в .env:

   ```
   AI_PROVIDER=openai
   AI_API_KEY=sk-xxxxxxxxxx
   AI_MODEL=gpt-4o-mini
   ```

## Управление сервисами

```bash
# Запуск
docker-compose up --build

# Остановка  
docker-compose down

# Просмотр логов
docker-compose -f docker/docker-compose.yml logs

# Перезапуск отдельного сервиса
docker-compose -f docker/docker-compose.yml restart backend
```

## Структура проекта

```
ai-trainer/
├── backend/           # FastAPI приложение
├── frontend/          # React приложение  
├── langflow/          # AI обработка
├── database/          # SQL схема и данные
├── docker/            # Docker конфигурация
└── README.md
```

## Безопасность

- Все данные хранятся локально
- JWT токены для авторизации
- Хеширование паролей bcrypt
- Изоляция сервисов в Docker сети

## Поддержка

При возникновении проблем:

1. Проверьте логи: `docker-compose -f docker/docker-compose.yml logs`
2. Убедитесь, что все сервисы запущены: `docker ps`
3. Проверьте API ключ в файле .env
4. Убедитесь в доступности API DeepSeek/OpenAI

## Лицензия

Проект создан для хахаккатона