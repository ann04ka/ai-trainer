from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    full_name: str
    email: EmailStr
    position: Optional[str] = None
    department: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Scenario schemas
class ScenarioBase(BaseModel):
    name: str
    description: Optional[str] = None
    difficulty: Optional[str] = "medium"
    category: Optional[str] = None

class ScenarioCreate(ScenarioBase):
    content: Optional[dict] = None

class ScenarioUpdate(ScenarioBase):
    content: Optional[dict] = None
    is_active: Optional[bool] = None

class ScenarioResponse(ScenarioBase):
    id: int
    content: Optional[dict] = None
    is_active: bool
    creator_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Training Session schemas
class TrainingSessionCreate(BaseModel):
    scenario_id: int

class TrainingSessionResponse(BaseModel):
    id: int
    scenario_id: int
    status: str
    score: Optional[int] = None
    feedback: Optional[dict] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
