from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.api.deps import get_db, get_current_user
from app.api.schemas import ScenarioCreate, ScenarioUpdate, ScenarioResponse
from app.database.models import Scenario, User

router = APIRouter()
logger = logging.getLogger("uvicorn.error")

@router.get("/", response_model=List[ScenarioResponse])
def get_scenarios(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    scenarios = db.query(Scenario).offset(skip).limit(limit).all()
    # DEBUG: логируем имена сценариев
    names = [s.name for s in scenarios]
    logger.debug(f"Пользователь {current_user.email} видит сценарии: {names}")
    return scenarios

@router.get("/{scenario_id}", response_model=ScenarioResponse)
def get_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    scenario = db.query(Scenario).filter(
        Scenario.id == scenario_id, 
    ).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    return scenario

@router.post("/", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED)
def create_scenario(
    scenario: ScenarioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_scenario = Scenario(
        name=scenario.name,
        title=scenario.name,  # Используем name для title
        scenario_type="custom",
        description=scenario.description,
        # status="active"
    )
    db.add(new_scenario)
    db.commit()
    db.refresh(new_scenario)
    return new_scenario

@router.put("/{scenario_id}", response_model=ScenarioResponse)
def update_scenario(
    scenario_id: int,
    scenario_update: ScenarioUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    # Обновляем только переданные поля
    for field, value in scenario_update.dict(exclude_unset=True).items():
        setattr(scenario, field, value)
    
    db.commit()
    db.refresh(scenario)
    return scenario

@router.delete("/{scenario_id}")
def delete_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scenario not found"
        )
    
    db.commit()
    return {"message": "Scenario deleted successfully"}
