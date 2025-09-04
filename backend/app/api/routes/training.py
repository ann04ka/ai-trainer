from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.api.deps import get_db, get_current_user
from app.api.schemas import TrainingSessionCreate, TrainingSessionResponse
from app.database.models import TrainingSession, Scenario, User

router = APIRouter()

@router.get("/sessions", response_model=List[TrainingSessionResponse])
def get_training_sessions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sessions = db.query(TrainingSession).filter(
        TrainingSession.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    return sessions

@router.get("/sessions/{session_id}", response_model=TrainingSessionResponse)
def get_training_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training session not found"
        )
    return session

@router.post("/start", response_model=TrainingSessionResponse, status_code=status.HTTP_201_CREATED)
def start_training_session(
    session_data: TrainingSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Проверяем существование сценария
    scenario = db.query(Scenario).filter(
        Scenario.id == session_data.scenario_id,
        Scenario.is_active == True
    ).first()

    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )

    # Создаем новую сессию тренировки
    new_session = TrainingSession(
        user_id=current_user.id,
        scenario_id=scenario.id,
        status="in_progress"
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return new_session

@router.put("/sessions/{session_id}/complete")
def complete_training_session(
    session_id: int,
    score: int,
    feedback: dict = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training session not found"
        )

    if session.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session already completed"
        )

    session.status = "completed"
    session.score = score
    session.feedback = feedback
    session.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(session)

    return {"message": "Training session completed successfully"}

@router.post("/chat/{session_id}")
def chat_with_ai(
    session_id: int,
    message: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training session not found"
        )

    if session.status != "in_progress":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session is not active"
        )

    # Здесь можно интегрировать с LangFlow или другим AI провайдером
    # Пока возвращаем простой ответ
    ai_response = f"Это ответ ИИ на сообщение: {message}"

    return {
        "message": message,
        "response": ai_response,
        "timestamp": datetime.utcnow()
    }
