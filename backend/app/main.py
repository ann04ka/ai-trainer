from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database.connection import engine, get_db
from app.database.models import Base, User, Scenario
from app.api.routes import auth, admin, training, scenarios
from app.core.security import get_password_hash

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Trainer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(training.router, prefix="/api/training", tags=["training"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])


@app.on_event("startup")
def create_initial_users():
    db: Session = next(get_db())
    initial_accounts = [
        {"email": "admin@example.com", "full_name": "Administrator", "password": "admin123", "role": "admin"},
        {"email": "user@user.com", "full_name": "Default User",   "password": "user123",  "role": "user"},
    ]
    for acct in initial_accounts:
        if not db.query(User).filter(User.email == acct["email"]).first():
            hashed = get_password_hash(acct["password"])
            user = User(
                email=acct["email"],
                full_name=acct["full_name"],
                hashed_password=hashed,
                role=acct["role"],
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)


@app.on_event("startup")
def create_initial_scenarios():
    db: Session = next(get_db())
    initial_scenarios = [
        {
            "name": "Работа с недовольным клиентом",
            "description": "Сценарий для отработки навыков работы с конфликтными ситуациями в торговом зале",
            "tone": "мягкий",
            "evaluation_type": "both",
            "status": "active",
        },
        {
            "name": "Презентация товара покупателю",
            "description": "Тренировка навыков презентации и продажи товаров",
            "tone": "нейтральный",
            "evaluation_type": "after_all",
            "status": "active",
        },
        {
            "name": "Работа в команде",
            "description": "Развитие навыков командной работы и коммуникации с коллегами",
            "tone": "мягкий",
            "evaluation_type": "both",
            "status": "active",
        },
    ]
    creator_id = 1

    for sc in initial_scenarios:
        exists = db.query(Scenario).filter(Scenario.name == sc["name"]).first()
        if not exists:
            new_sc = Scenario(
                name=sc["name"],
                description=sc["description"],
                tone=sc["tone"],
                evaluation_type=sc["evaluation_type"],
                status=sc["status"],
                created_by=creator_id
            )
            db.add(new_sc)
    db.commit()


@app.get("/")
def root():
    return {"message": "AI Trainer API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
