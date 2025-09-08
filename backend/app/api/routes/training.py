# app/api/routes/training.py
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
import logging

from app.api.deps import get_db, get_current_user
from app.api.schemas import (
    TrainingSessionCreate,
    TrainingSessionResponse,
    ChatMessageRequest,
    CompleteSessionRequest,
    EvaluationRequest,
    ChatResponse,
)
from app.database.models import TrainingSession, Scenario, User
from app.services.langflow_client import run_flow

logger = logging.getLogger("uvicorn.error")
router = APIRouter()

@router.get("/sessions", response_model=List[TrainingSessionResponse])
def get_training_sessions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(TrainingSession)
        .filter(TrainingSession.user_id == current_user.id)
        .order_by(TrainingSession.started_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return sessions

@router.get("/sessions/{session_id}", response_model=TrainingSessionResponse)
def get_training_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training session not found")
    return session

@router.post("/start", response_model=TrainingSessionResponse, status_code=status.HTTP_201_CREATED)
def start_training_session(
    session_data: TrainingSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scenario = db.query(Scenario).filter(Scenario.id == session_data.scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scenario not found")

    new_session = TrainingSession(
        user_id=current_user.id,
        scenario_id=scenario.id,
        status="in_progress",
        started_at=datetime.utcnow(),
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@router.post("/chat/{session_id}", response_model=ChatResponse)
async def chat_with_ai(
    session_id: int,
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training session not found")
    if session.status != "in_progress":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Session is not active")

    ai = await run_flow(payload.message, session_id=str(session_id))
    return {"message": ai.get("message", "Спасибо, продолжим."), "is_question": True, "evaluation": None}

# Hint models
class HintRequest(BaseModel):
    session_id: int

class HintResponse(BaseModel):
    hint: str

@router.post("/sessions/{session_id}/hint", response_model=HintResponse)
async def request_hint(
    session_id: int,
    payload: HintRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training session not found")
    if session.status != "in_progress":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Session is not active")

    prompt = (
        "Дай одну краткую, полезную подсказку для следующего шага в тренировке soft-skills. "
        "Формулируй на русском, 1-2 предложения."
    )
    ai = await run_flow(prompt, session_id=f"hint-{session_id}")
    hint_text = ai.get("message", "Подсказка: сформулируйте уточняющий вопрос.")
    return {"hint": hint_text}

@router.post("/sessions/{session_id}/evaluation")
async def request_evaluation(
    session_id: int,
    payload: EvaluationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training session not found")

    history_text = "Нет истории."
    eval_prompt = (
        "Оцени диалог тренировки soft skills по шкале 0-100, "
        "дай краткую обратную связь и 3 рекомендации. "
        f"История:\n{history_text}\n"
        "Верни JSON с полями: score, feedback, recommendations."
    )
    ai = await run_flow(eval_prompt, session_id=f"eval-{session_id}")
    return {"message": ai.get("message", "Оценка сформирована.")}

@router.put("/sessions/{session_id}/complete")
def complete_training_session(
    session_id: int,
    payload: CompleteSessionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Training session not found")
    if session.status == "completed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Session already completed")

    session.status = "completed"
    session.score = payload.score
    session.feedback = payload.feedback
    session.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(session)
    return {"message": "Training session completed successfully"}
