from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, JSON, Text, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database.connection import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    position = Column(String(255))
    department = Column(String(255))
    org_structure = Column(JSON)
    role = Column(String(50), default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    training_sessions = relationship("TrainingSession", back_populates="user")

class Scenario(Base):
    __tablename__ = "scenarios"
    
    id = Column(Integer, primary_key=True, index=True)
    scenario_type = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text)
    scenarios_type_id = Column(Integer)
    difficulty_level = Column(Integer)
    hint = Column(Text)
    difficulty = Column(Integer)
    priority_level = Column(Integer)
    category_id = Column(Integer)
    tone_type_id = Column(Integer)
   # status = Column(String(50), default="active")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    training_sessions = relationship("TrainingSession", back_populates="scenario")

class TrainingSession(Base):
    __tablename__ = "training_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    scenario_id = Column(Integer, ForeignKey("scenarios.id"))
    status = Column(String(50), default="in_progress")
    score = Column(Integer)
    feedback = Column(JSON)
    started_at = Column(TIMESTAMP, server_default=func.now())
    completed_at = Column(TIMESTAMP)
    
    # Relationships
    user = relationship("User", back_populates="training_sessions")
    scenario = relationship("Scenario", back_populates="training_sessions")