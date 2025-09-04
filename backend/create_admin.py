#!/usr/bin/env python3
"""
Скрипт для создания администратора в базе данных
Запуск: python create_admin.py
"""

import sys
import os
sys.path.append('/app')

from sqlalchemy.orm import Session
from app.database.connection import SessionLocal, engine
from app.database.models import Base, User
from app.core.security import get_password_hash

def create_admin():
    """Создает администратора в базе данных"""

    # Создаем таблицы если их нет
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Проверяем, есть ли уже администратор
        admin_user = db.query(User).filter(User.email == "admin@example.com").first()
        if admin_user:
            print("Администратор уже существует!")
            return

        # Создаем администратора
        hashed_password = get_password_hash("admin123")
        admin = User(
            full_name="System Administrator",
            email="admin@example.com",
            hashed_password=hashed_password,
            role="admin",
            position="System Administrator",
            department="IT",
            is_active=True
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print(f"Администратор создан успешно!")
        print(f"Email: admin@example.com")
        print(f"Password: admin123")
        print(f"ID: {admin.id}")

    except Exception as e:
        print(f"Ошибка при создании администратора: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
