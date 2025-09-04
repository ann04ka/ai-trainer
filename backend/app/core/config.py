import os
from typing import Optional

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://ai_trainer_user:ai_trainer_password@postgres:5432/ai_trainer")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your_secret_key_here")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # LangFlow settings
    LANGFLOW_URL: str = os.getenv("LANGFLOW_URL", "http://langflow:7860")

    # AI Provider settings
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "deepseek")
    AI_API_KEY: str = os.getenv("AI_API_KEY", "your_api_key_here")
    AI_MODEL: str = os.getenv("AI_MODEL", "deepseek-chat")

settings = Settings()
