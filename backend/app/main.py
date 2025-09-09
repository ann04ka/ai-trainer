# backend/app/main.py
import logging
import os
import time
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal, Base, engine, get_db
from app.database.models import User, Scenario, TrainingSession
from app.api.routes import auth, admin, training, scenarios
from app.core.security import get_password_hash

logger = logging.getLogger("uvicorn.error")

# Создание таблиц
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Trainer API", version="1.0.0")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"Path: {request.url.path} completed in {process_time:.4f}s")
    return response

@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        logger.exception(f"Unhandled error at {request.url}: {exc}")
        return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(training.router, prefix="/api/training", tags=["training"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])

@app.on_event("startup")
def create_initial_users():
    db: Session = SessionLocal()
    initial_accounts = [
        {"email": "admin@example.com", "full_name": "Administrator", "password": "admin123", "role": "admin"},
        {"email": "user@user.com", "full_name": "Default User", "password": "user123", "role": "user"},
    ]
    
    try:
        for acct in initial_accounts:
            if not db.query(User).filter(User.email == acct["email"]).first():
                hashed = get_password_hash(acct["password"])
                user = User(
                    email=acct["email"],
                    full_name=acct["full_name"],
                    hashed_password=hashed,
                    role=acct["role"],
                    is_active=True,
                )
                db.add(user)
                db.commit()
                logger.info(f"Created user: {acct['email']}")
    finally:
        db.close()

@app.on_event("startup")
def create_initial_scenarios():
    db: Session = SessionLocal()
    initial_scenarios = [
        {
            "name": "Работа с недовольным клиентом",
            "title": "Работа с недовольным клиентом",
            "description": "Сценарий для отработки навыков работы с конфликтными ситуациями в торговом зале",
            "scenario_type": "тренировка",
            "difficulty_level": 3,
            "difficulty": 2,
            "hint": "Проявите понимание и готовность помочь, не вступая в конфликт.",
            "priority_level": 1,
        },
        {
            "name": "Презентация товара покупателю",
            "title": "Презентация товара покупателю", 
            "description": "Тренировка навыков презентации и продажи товаров",
            "scenario_type": "тренировка",
            "difficulty_level": 2,
            "difficulty": 2,
            "hint": "Задавайте уточняющие вопросы, чтобы понять потребности клиента.",
            "priority_level": 1,
        },
        {
            "name": "Работа в команде",
            "title": "Работа в команде",
            "description": "Развитие навыков командной работы и коммуникации с коллегами", 
            "scenario_type": "тренировка",
            "difficulty_level": 3,
            "difficulty": 2,
            "hint": "Проявите понимание и готовность найти компромисс.",
            "priority_level": 1,
        },
    ]
    
    try:
        for sc in initial_scenarios:
            if not db.query(Scenario).filter(Scenario.name == sc["name"]).first():
                db.add(Scenario(**sc))
                db.commit()
                logger.info(f"Created scenario: {sc['name']}")
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "AI Trainer API is running"}

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute("SELECT 1")
    return {"status": "healthy", "ai_configured": bool(os.getenv("AI_API_KEY"))}
