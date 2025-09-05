import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://ai_trainer_user:ai_trainer_password@db:5432/ai_trainer"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Создаём Base здесь и экспортируем
Base = declarative_base()

def get_db():
    """FastAPI-зависимость: выдаёт сессию БД и закрывает её."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
