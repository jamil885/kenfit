from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session\nfrom typing import Literal

from app.core.security import get_current_user
from app.db.session import get_db
from app.engine.advanced_training import life_stage_guidance\nfrom app.engine.female_athlete import build_female_athlete_guidance
from app.models.fitness_profile import FitnessProfile
from app.models.user import User
from app.schemas.training import (
    FemaleAthleteGuidanceResponse,
    GenerateRequest,
    ProgressionRequest,
    TrainingPlanResponse,
)
from app.services.recommendations import generate, progression

router = APIRouter(prefix="/recommendations", tags=["Rule based recommendations"])


@router.get("/female-athlete", response_model=FemaleAthleteGuidanceResponse)
def female_athlete_guidance(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = db.scalar(select(FitnessProfile).where(FitnessProfile.user_id == user.id))
    discipline = profile.preferred_discipline if profile is not None else None
    return build_female_athlete_guidance(discipline)


@router.post("/training-plan", response_model=TrainingPlanResponse, status_code=201)
def plan(
    data: GenerateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return generate(db, data, user.id)


@router.post("/progression")
def progress(
    data: ProgressionRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return progression(db, data.log_id, user.id)



@router.get("/life-stage")
def female_life_stage_guidance(
    stage: Literal["pregnancy", "postpartum", "perimenopause", "menopause"] = Query(...),
    postpartum_months: int | None = Query(None, ge=0, le=36),
    user: User = Depends(get_current_user),
):
    if stage != "postpartum" and postpartum_months is not None:
        from fastapi import HTTPException

        raise HTTPException(422, "postpartum_months is only valid for the postpartum stage")
    return life_stage_guidance(stage, postpartum_months)
