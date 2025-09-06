-- Создание базы данных
CREATE DATABASE IF NOT EXISTS ai_trainer;

-- Использование базы данных
\c ai_trainer;

-- Создание расширений
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Пользователи системы
CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  full_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  position VARCHAR(255),
  department VARCHAR(255),
  org_structure JSONB,
  role VARCHAR(50) DEFAULT 'user',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Вставка тестового администратора (пароль: admin123)
INSERT INTO users (full_name, email, hashed_password, role, is_active)
VALUES
  (
    'Administrator',
    'admin@example.com',
    '$2b$12$2tiZPSRnFQqZei/L2hq5POkqh72lkYwcOWMVRYWEKDnEOKoN5z6Xy',
    'admin',
    TRUE
  ),
  (
    'Test User',
    'user@user.com',
    '$2b$12$mBGD9fxRjSghixXk69M/o.ttzcrMIxW59O8/Ahpn269pTAXPwa5qS',
    'user',
    TRUE
  )
ON CONFLICT (email) DO NOTHING;

-- Критерии оценки
CREATE TABLE IF NOT EXISTS evaluation_criteria (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  scale_description JSONB,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Сценарии тренировок
CREATE TABLE IF NOT EXISTS scenarios (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  tone VARCHAR(50) DEFAULT 'neutral',
  evaluation_type VARCHAR(50) DEFAULT 'both',
  status VARCHAR(50) DEFAULT 'active',
  created_by INTEGER REFERENCES users(id),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Вопросы в сценариях
CREATE TABLE IF NOT EXISTS scenario_questions (
  id SERIAL PRIMARY KEY,
  scenario_id INTEGER REFERENCES scenarios(id) ON DELETE CASCADE,
  question_order INTEGER NOT NULL,
  question_text TEXT NOT NULL,
  best_answer TEXT,
  hint TEXT,
  skill VARCHAR(255),
  criteria JSONB,
  improvement_recommendation TEXT,
  branches JSONB,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Тренировочные сессии
CREATE TABLE IF NOT EXISTS training_sessions (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id),
  scenario_id INTEGER REFERENCES scenarios(id),
  status VARCHAR(50) DEFAULT 'active',
  start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  end_time TIMESTAMP,
  duration_seconds INTEGER,
  attempts_used INTEGER DEFAULT 0,
  final_score DECIMAL(5,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Диалоги и ответы
CREATE TABLE IF NOT EXISTS session_messages (
  id SERIAL PRIMARY KEY,
  session_id INTEGER REFERENCES training_sessions(id) ON DELETE CASCADE,
  question_id INTEGER REFERENCES scenario_questions(id),
  message_type VARCHAR(50),
  content TEXT NOT NULL,
  is_user_message BOOLEAN DEFAULT FALSE,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Оценки ответов
CREATE TABLE IF NOT EXISTS answer_evaluations (
  id SERIAL PRIMARY KEY,
  session_id INTEGER REFERENCES training_sessions(id),
  question_id INTEGER REFERENCES scenario_questions(id),
  user_answer TEXT,
  criteria_scores JSONB,
  total_score DECIMAL(5,2),
  feedback TEXT,
  recommendations TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для оптимизации
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON training_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_scenario_id ON training_sessions(scenario_id);
CREATE INDEX IF NOT EXISTS idx_messages_session_id ON session_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_evaluations_session_id ON answer_evaluations(session_id);
CREATE INDEX IF NOT EXISTS idx_questions_scenario_id ON scenario_questions(scenario_id);
