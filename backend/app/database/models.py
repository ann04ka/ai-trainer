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
    created_scenarios = relationship("Scenario", back_populates="creator")
    training_sessions = relationship("TrainingSession", back_populates="user")

class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    content = Column(JSON)
    difficulty = Column(String(50), default="medium")
    category = Column(String(100))
    is_active = Column(Boolean, default=True)
    creator_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    creator = relationship("User", back_populates="created_scenarios")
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
