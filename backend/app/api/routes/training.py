from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from datetime import datetime

from app.database.connection import get_db
from app.database.models import TrainingSession, User, Scenario, SessionMessage, AnswerEvaluation
from app.services.langflow_service import langflow_service
from app.services.evaluation_service import evaluation_service
from app.api.deps import get_current_user
from pydantic import BaseModel

router = APIRouter()

class MessageRequest(BaseModel):
    message: str

class SessionResponse(BaseModel):
    session_id: int
    ai_message: str
    status: str

@router.post("/sessions/start", response_model=SessionResponse)
async def start_training_session(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Начать новую тренировочную сессию"""
    # Получить сценарий
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")

    # Создать новую сессию
    session = TrainingSession(
        user_id=current_user.id,
        scenario_id=scenario_id,
        status="active"
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Подготовить данные для Langflow
    user_data = {
        "id": current_user.id,
        "name": current_user.full_name,
        "position": current_user.position,
        "department": current_user.department
    }

    scenario_data = {
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
        "tone": scenario.tone,
        "evaluation_type": scenario.evaluation_type
    }

    try:
        # Инициализировать сессию в Langflow
        langflow_response = await langflow_service.start_training_session(
            user_data, scenario_data
        )

        # Получить первый вопрос
        questions = db.query(ScenarioQuestion).filter(
            ScenarioQuestion.scenario_id == scenario_id
        ).order_by(ScenarioQuestion.question_order).all()

        if questions:
            first_question = questions[0]
            greeting = f"Здравствуйте, {current_user.full_name}! "
            greeting += f"Добро пожаловать на тренировку '{scenario.name}'.

"
            greeting += first_question.question_text

            # Сохранить первое сообщение от AI
            message = SessionMessage(
                session_id=session.id,
                question_id=first_question.id,
                message_type="question",
                content=greeting,
                is_user_message=False
            )
            db.add(message)
            db.commit()

            return SessionResponse(
                session_id=session.id,
                ai_message=greeting,
                status="started"
            )
        else:
            raise HTTPException(status_code=400, detail="Сценарий не содержит вопросов")

    except Exception as e:
        # Если ошибка, отметить сессию как неудачную
        session.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Ошибка при инициализации тренировки: {str(e)}")

@router.post("/sessions/{session_id}/message")
async def send_message(
    session_id: int,
    request: MessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Отправить сообщение в тренировочной сессии"""
    # Проверить сессию
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id,
        TrainingSession.status == "active"
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Активная сессия не найдена")

    # Сохранить сообщение пользователя
    user_message = SessionMessage(
        session_id=session_id,
        message_type="answer",
        content=request.message,
        is_user_message=True
    )
    db.add(user_message)
    db.commit()

    # Получить следующий вопрос или сгенерировать ответ
    questions = db.query(ScenarioQuestion).filter(
        ScenarioQuestion.scenario_id == session.scenario_id
    ).order_by(ScenarioQuestion.question_order).all()

    # Подсчитать количество ответов пользователя
    answered_count = db.query(SessionMessage).filter(
        SessionMessage.session_id == session_id,
        SessionMessage.is_user_message == True,
        SessionMessage.message_type == "answer"
    ).count()

    if answered_count < len(questions):
        # Есть еще вопросы
        next_question = questions[answered_count]
        ai_response = f"Спасибо за ваш ответ! Переходим к следующему вопросу:

{next_question.question_text}"

        ai_message = SessionMessage(
            session_id=session_id,
            question_id=next_question.id,
            message_type="question",
            content=ai_response,
            is_user_message=False
        )
    else:
        # Все вопросы отвечены
        ai_response = "Спасибо за участие в тренировке! Все вопросы отвечены. Вы можете запросить оценку тренировки."

        ai_message = SessionMessage(
            session_id=session_id,
            message_type="completion",
            content=ai_response,
            is_user_message=False
        )

    db.add(ai_message)
    db.commit()

    return {
        "ai_message": ai_response,
        "session_id": session_id,
        "status": "active"
    }

@router.post("/sessions/{session_id}/hint")
async def request_hint(
    session_id: int,
    question_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Запросить подсказку"""
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id,
        TrainingSession.status == "active"
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Активная сессия не найдена")

    # Получить текущий вопрос
    if not question_id:
        last_question_msg = db.query(SessionMessage).filter(
            SessionMessage.session_id == session_id,
            SessionMessage.message_type == "question"
        ).order_by(SessionMessage.timestamp.desc()).first()

        if last_question_msg:
            question_id = last_question_msg.question_id

    if question_id:
        question = db.query(ScenarioQuestion).filter(
            ScenarioQuestion.id == question_id
        ).first()

        if question and question.hint:
            hint_message = f"💡 Подсказка: {question.hint}"
        else:
            hint_message = "К сожалению, подсказка для этого вопроса недоступна."
    else:
        hint_message = "Не удалось определить текущий вопрос для подсказки."

    # Сохранить подсказку
    hint = SessionMessage(
        session_id=session_id,
        question_id=question_id,
        message_type="hint",
        content=hint_message,
        is_user_message=False
    )
    db.add(hint)
    db.commit()

    return {
        "hint": hint_message,
        "session_id": session_id
    }

@router.post("/sessions/{session_id}/evaluate")
async def request_evaluation(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Запросить оценку тренировки"""
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")

    try:
        # Выполнить оценку через сервис
        evaluation_result = await evaluation_service.evaluate_session(session_id, db)

        if evaluation_result["success"]:
            # Обновить статус сессии
            session.status = "completed"
            session.end_time = datetime.utcnow()
            session.final_score = evaluation_result["evaluation"]["total_score"]

            # Рассчитать длительность
            if session.start_time:
                duration = datetime.utcnow() - session.start_time
                session.duration_seconds = int(duration.total_seconds())

            db.commit()

            return {
                "evaluation": evaluation_result["evaluation"],
                "session_id": session_id,
                "status": "completed"
            }
        else:
            raise HTTPException(status_code=500, detail=evaluation_result["error"])

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении оценки: {str(e)}")

@router.get("/sessions/{session_id}/history")
async def get_session_history(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить историю сообщений сессии"""
    session = db.query(TrainingSession).filter(
        TrainingSession.id == session_id,
        TrainingSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")

    messages = db.query(SessionMessage).filter(
        SessionMessage.session_id == session_id
    ).order_by(SessionMessage.timestamp).all()

    return {
        "session_id": session_id,
        "messages": [
            {
                "id": msg.id,
                "type": msg.message_type,
                "content": msg.content,
                "is_user": msg.is_user_message,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in messages
        ]
    }

@router.get("/sessions/my")
async def get_my_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список сессий пользователя"""
    sessions = db.query(TrainingSession).filter(
        TrainingSession.user_id == current_user.id
    ).order_by(TrainingSession.created_at.desc()).all()

    return {
        "sessions": [
            {
                "id": session.id,
                "scenario_name": session.scenario.name,
                "status": session.status,
                "start_time": session.start_time.isoformat(),
                "end_time": session.end_time.isoformat() if session.end_time else None,
                "final_score": float(session.final_score) if session.final_score else None,
                "duration_seconds": session.duration_seconds
            }
            for session in sessions
        ]
    }
