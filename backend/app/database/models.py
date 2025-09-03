from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, Boolean, DECIMAL, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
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
    tone = Column(String(50), default="neutral")
    evaluation_type = Column(String(50), default="both")
    status = Column(String(50), default="active")
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    creator = relationship("User", back_populates="created_scenarios")
    questions = relationship("ScenarioQuestion", back_populates="scenario", cascade="all, delete-orphan")
    training_sessions = relationship("TrainingSession", back_populates="scenario")

class ScenarioQuestion(Base):
    __tablename__ = "scenario_questions"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id", ondelete="CASCADE"))
    question_order = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    best_answer = Column(Text)
    hint = Column(Text)
    skill = Column(String(255))
    criteria = Column(JSON)
    improvement_recommendation = Column(Text)
    branches = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    scenario = relationship("Scenario", back_populates="questions")

class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    scenario_id = Column(Integer, ForeignKey("scenarios.id"))
    status = Column(String(50), default="active")
    start_time = Column(TIMESTAMP, server_default=func.now())
    end_time = Column(TIMESTAMP)
    duration_seconds = Column(Integer)
    attempts_used = Column(Integer, default=0)
    final_score = Column(DECIMAL(3,2))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="training_sessions")
    scenario = relationship("Scenario", back_populates="training_sessions")
    messages = relationship("SessionMessage", back_populates="session", cascade="all, delete-orphan")
    evaluations = relationship("AnswerEvaluation", back_populates="session", cascade="all, delete-orphan")

class SessionMessage(Base):
    __tablename__ = "session_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("training_sessions.id", ondelete="CASCADE"))
    question_id = Column(Integer, ForeignKey("scenario_questions.id"))
    message_type = Column(String(50))
    content = Column(Text, nullable=False)
    is_user_message = Column(Boolean, default=False)
    timestamp = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    session = relationship("TrainingSession", back_populates="messages")

class AnswerEvaluation(Base):
    __tablename__ = "answer_evaluations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("training_sessions.id"))
    question_id = Column(Integer, ForeignKey("scenario_questions.id"))
    user_answer = Column(Text)
    criteria_scores = Column(JSON)
    total_score = Column(DECIMAL(3,2))
    feedback = Column(Text)
    recommendations = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    session = relationship("TrainingSession", back_populates="evaluations")

class EvaluationCriteria(Base):
    __tablename__ = "evaluation_criteria"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    scale_description = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.now())
