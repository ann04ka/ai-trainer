from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# User schemas
class UserCreate(BaseModel):
    full_name: str
    email: str
    password: str
    position: Optional[str] = None
    department: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    position: Optional[str] = None
    department: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Scenario schemas
class ScenarioCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ScenarioUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    # status: Optional[str] = None

class ScenarioResponse(BaseModel):
    id: int
    name: str
    title: str
    description: Optional[str] = None
    scenario_type: str
    # status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Training session schemas
class TrainingSessionCreate(BaseModel):
    scenario_id: int

class TrainingSessionResponse(BaseModel):
    id: int
    user_id: int
    scenario_id: int
    # status: str
    score: Optional[int] = None
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Token schema
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
