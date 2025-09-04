from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import engine
from app.database.models import Base
from app.api.routes import auth, admin, training, scenarios

# Создание таблиц
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Trainer API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутов
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(training.router, prefix="/api/training", tags=["training"])
app.include_router(scenarios.router, prefix="/api/scenarios", tags=["scenarios"])

@app.get("/")
def root():
    return {"message": "AI Trainer API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
