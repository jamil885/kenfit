from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.engine.female_athlete import build_female_athlete_guidance
from app.engine.advanced_training import (
    build_discipline_blueprint,
    DISCIPLINE_EXERCISES,
    EXERCISE_CATALOG,
    life_stage_guidance,
    performance_metrics,
    volume_status,
    weekly_muscle_volume,
)
from app.models.fitness_profile import FitnessProfile
from app.models.user import User
from app.schemas.training import (
    AdvancedBlueprintRequest,
    FemaleAthleteGuidanceResponse,
    LifeStageGuidanceRequest,
    PerformanceSummaryRequest,
    WeeklyVolumeRequest,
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



@router.post("/training-blueprint")
def advanced_training_blueprint(
    data: AdvancedBlueprintRequest,
    user: User = Depends(get_current_user),
):
    """Return a structured discipline-specific blueprint, not a persisted plan."""
    blueprint = build_discipline_blueprint(
        data.discipline, data.fitness_level, data.weeks
    )
    return blueprint


@router.post("/weekly-volume")
def weekly_volume(
    data: WeeklyVolumeRequest,
    user: User = Depends(get_current_user),
):
    """Calculate effective weekly muscle sets from supplied session data."""
    volume = weekly_muscle_volume(
        [session.model_dump() for session in data.sessions]
    )
    return {
        "volume": volume,
        "interpretation": volume_status(volume, data.goal),
        "notice": (
            "Primary muscles count as 1 set and secondary muscles as 0.5. "
            "This is a planning estimate, not a validated physiological measurement."
        ),
    }


@router.post("/performance-summary")
def performance_summary(
    data: PerformanceSummaryRequest,
    user: User = Depends(get_current_user),
):
    """Summarize user-supplied training metrics without inferring injury risk."""
    return performance_metrics(
        [session.model_dump(exclude_none=True) for session in data.sessions]
    )


@router.post("/life-stage-guidance")
def athlete_life_stage_guidance(
    data: LifeStageGuidanceRequest,
    user: User = Depends(get_current_user),
):
    """Safety-first guidance; does not clear or prescribe clinical return to sport."""
    return life_stage_guidance(data.stage, data.discipline)



@router.get("/exercise-taxonomy")
def exercise_taxonomy(user: User = Depends(get_current_user)):
    """Return the versioned movement/muscle taxonomy used by volume analytics."""
    return {
        "exercises": [
            {
                "code": code,
                "discipline": values[0],
                "movement_pattern": values[1],
                "primary_muscles": list(values[2]),
                "secondary_muscles": list(values[3]),
            }
            for code, values in sorted(EXERCISE_CATALOG.items())
        ],
        "discipline_catalogue": DISCIPLINE_EXERCISES,
        "volume_method": {
            "primary_set_credit": 1.0,
            "secondary_set_credit": 0.5,
            "minimum_rpe_included": 6,
        },
    }
