# backend/app/api/routes/training.py  
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from pydantic import BaseModel
import logging

from app.api.deps import get_db, get_current_user
from app.api.schemas import (
    TrainingSessionCreate, TrainingSessionResponse, ChatMessageRequest,
    CompleteSessionRequest, EvaluationRequest, ChatResponse,
)
from app.database.models import TrainingSession, Scenario, User
from app.services.ai_service import chat_with_ai, get_hint, get_evaluation

logger = logging.getLogger("uvicorn.error")
router = APIRouter()

@router.get("/sessions", response_model=List[TrainingSessionResponse])
def get_training_sessions(
    skip: int = 0, limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(TrainingSession)
        .filter(TrainingSession.user_id == current_user.id)
        .order_by(TrainingSession.started_at.desc())
        .offset(skip).limit(limit).all()
    )
    return sessions

@router.get("/sessions/{session_id}", response_model=TrainingSessionResponse)
def get_training_session(
    session_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    return session

@router.post("/start", response_model=TrainingSessionResponse, status_code=201)
def start_training_session(
    session_data: TrainingSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scenario = db.query(Scenario).filter(Scenario.id == session_data.scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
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
async def chat_with_trainer(
    session_id: int, payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    if session.status != "in_progress":
        raise HTTPException(status_code=400, detail="Session is not active")
    
    try:
        # Получаем сценарий для контекста
        scenario = db.query(Scenario).filter(Scenario.id == session.scenario_id).first()
        context_message = f"Сценарий тренировки: {scenario.title}. Сообщение пользователя: {payload.message}"
        
        ai_response = await chat_with_ai(context_message, str(session_id))
        return {"message": ai_response, "is_question": True, "evaluation": None}
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return {"message": "Спасибо за ваш ответ. Расскажите больше о ситуации.", "is_question": True, "evaluation": None}

class HintRequest(BaseModel):
    session_id: int

class HintResponse(BaseModel):
    hint: str

@router.post("/sessions/{session_id}/hint", response_model=HintResponse)
async def request_hint(
    session_id: int, payload: HintRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    
    try:
        scenario = db.query(Scenario).filter(Scenario.id == session.scenario_id).first()
        context = f"{scenario.title}: {scenario.description}"
        hint_text = await get_hint(context)
        return {"hint": hint_text}
    except Exception as e:
        logger.error(f"Hint error: {e}")
        return {"hint": scenario.hint if scenario and scenario.hint else "Попробуйте задать уточняющий вопрос."}

@router.post("/sessions/{session_id}/evaluation")
async def request_evaluation(
    session_id: int, payload: EvaluationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    
    try:
        scenario = db.query(Scenario).filter(Scenario.id == session.scenario_id).first()
        context = f"Сценарий: {scenario.title}. Тренировка завершена."
        evaluation = await get_evaluation(context)
        return {"message": evaluation}
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        return {"message": "Тренировка завершена успешно! Вы показали хорошие навыки коммуникации."}

@router.put("/sessions/{session_id}/complete")
def complete_training_session(
    session_id: int, payload: CompleteSessionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(TrainingSession)
        .filter(TrainingSession.id == session_id, TrainingSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Training session not found")
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Session already completed")
    
    session.status = "completed"
    session.score = payload.score
    session.feedback = payload.feedback
    session.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(session)
    return {"message": "Training session completed successfully"}
