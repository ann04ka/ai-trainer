from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.database.connection import get_db
from app.database.models import Scenario, ScenarioQuestion, User
from app.api.deps import get_current_user

router = APIRouter()

class ScenarioResponse(BaseModel):
    id: int
    name: str
    description: str = None
    tone: str
    evaluation_type: str
    status: str

class QuestionResponse(BaseModel):
    id: int
    question_order: int
    question_text: str
    skill: str = None
    hint: str = None

@router.get("/", response_model=List[ScenarioResponse])
async def get_scenarios(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список доступных сценариев"""
    scenarios = db.query(Scenario).filter(
        Scenario.status == "active"
    ).all()

    return [ScenarioResponse(**scenario.__dict__) for scenario in scenarios]

@router.get("/{scenario_id}")
async def get_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить детали сценария"""
    scenario = db.query(Scenario).filter(
        Scenario.id == scenario_id,
        Scenario.status == "active"
    ).first()

    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")

    return ScenarioResponse(**scenario.__dict__)

@router.get("/{scenario_id}/questions")
async def get_scenario_questions(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить вопросы сценария"""
    scenario = db.query(Scenario).filter(
        Scenario.id == scenario_id,
        Scenario.status == "active"
    ).first()

    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")

    questions = db.query(ScenarioQuestion).filter(
        ScenarioQuestion.scenario_id == scenario_id
    ).order_by(ScenarioQuestion.question_order).all()

    return {
        "scenario_id": scenario_id,
        "questions": [
            {
                "id": q.id,
                "question_order": q.question_order,
                "question_text": q.question_text,
                "skill": q.skill,
                "hint": q.hint
            }
            for q in questions
        ]
    }

@router.get("/questions/{question_id}")
async def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить детали вопроса"""
    question = db.query(ScenarioQuestion).filter(
        ScenarioQuestion.id == question_id
    ).first()

    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден")

    return {
        "id": question.id,
        "scenario_id": question.scenario_id,
        "question_text": question.question_text,
        "hint": question.hint,
        "skill": question.skill
    }
