from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.database.connection import get_db
from app.database.models import Scenario, ScenarioQuestion, User, TrainingSession
from app.api.deps import get_admin_user

router = APIRouter()

class ScenarioCreate(BaseModel):
    name: str
    description: str = None
    tone: str = "нейтральный"
    evaluation_type: str = "both"

class QuestionCreate(BaseModel):
    question_text: str
    best_answer: str = None
    hint: str = None
    skill: str = None
    criteria: List[str] = []
    improvement_recommendation: str = None

@router.get("/scenarios")
async def get_all_scenarios(
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Получить все сценарии для админа"""
    scenarios = db.query(Scenario).all()

    return {
        "scenarios": [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "tone": s.tone,
                "evaluation_type": s.evaluation_type,
                "status": s.status,
                "created_at": s.created_at.isoformat(),
                "questions_count": len(s.questions)
            }
            for s in scenarios
        ]
    }

@router.post("/scenarios")
async def create_scenario(
    scenario: ScenarioCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Создать новый сценарий"""
    db_scenario = Scenario(
        name=scenario.name,
        description=scenario.description,
        tone=scenario.tone,
        evaluation_type=scenario.evaluation_type,
        created_by=admin_user.id
    )

    db.add(db_scenario)
    db.commit()
    db.refresh(db_scenario)

    return {"message": "Сценарий создан", "scenario_id": db_scenario.id}

@router.delete("/scenarios/{scenario_id}")
async def delete_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Удалить сценарий"""
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()

    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")

    db.delete(scenario)
    db.commit()

    return {"message": "Сценарий удален"}

@router.get("/scenarios/{scenario_id}/questions")
async def get_scenario_questions_admin(
    scenario_id: int,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Получить вопросы сценария для админа"""
    questions = db.query(ScenarioQuestion).filter(
        ScenarioQuestion.scenario_id == scenario_id
    ).order_by(ScenarioQuestion.question_order).all()

    return {
        "questions": [
            {
                "id": q.id,
                "question_order": q.question_order,
                "question_text": q.question_text,
                "best_answer": q.best_answer,
                "hint": q.hint,
                "skill": q.skill,
                "criteria": q.criteria,
                "improvement_recommendation": q.improvement_recommendation
            }
            for q in questions
        ]
    }

@router.post("/scenarios/{scenario_id}/questions")
async def add_scenario_question(
    scenario_id: int,
    question: QuestionCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Добавить вопрос к сценарию"""
    # Проверяем существование сценария
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")

    # Определяем порядковый номер
    max_order = db.query(ScenarioQuestion).filter(
        ScenarioQuestion.scenario_id == scenario_id
    ).count()

    db_question = ScenarioQuestion(
        scenario_id=scenario_id,
        question_order=max_order + 1,
        question_text=question.question_text,
        best_answer=question.best_answer,
        hint=question.hint,
        skill=question.skill,
        criteria=question.criteria,
        improvement_recommendation=question.improvement_recommendation
    )

    db.add(db_question)
    db.commit()
    db.refresh(db_question)

    return {"message": "Вопрос добавлен", "question_id": db_question.id}

@router.get("/users")
async def get_all_users(
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Получить список всех пользователей"""
    users = db.query(User).all()

    return {
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "position": u.position,
                "department": u.department,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat()
            }
            for u in users
        ]
    }

@router.get("/sessions")
async def get_all_sessions(
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Получить список всех тренировочных сессий"""
    sessions = db.query(TrainingSession).all()

    return {
        "sessions": [
            {
                "id": s.id,
                "user_name": s.user.full_name,
                "scenario_name": s.scenario.name,
                "status": s.status,
                "start_time": s.start_time.isoformat(),
                "end_time": s.end_time.isoformat() if s.end_time else None,
                "final_score": float(s.final_score) if s.final_score else None,
                "duration_seconds": s.duration_seconds
            }
            for s in sessions
        ]
    }

@router.get("/dashboard")
async def get_admin_dashboard(
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_admin_user)
):
    """Получить данные для дашборда админа"""

    # Статистика
    total_users = db.query(User).count()
    total_scenarios = db.query(Scenario).count()
    total_sessions = db.query(TrainingSession).count()
    completed_sessions = db.query(TrainingSession).filter(
        TrainingSession.status == "completed"
    ).count()

    return {
        "stats": {
            "total_users": total_users,
            "total_scenarios": total_scenarios,
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions
        }
    }
