from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db
from app.engine.advanced_training import life_stage_guidance as base_life_stage_guidance
from app.engine.female_athlete import build_female_athlete_guidance
from app.engine.multisport_programming import (
    DISCIPLINE_EXERCISES,
    EXERCISE_CATALOG,
    build_discipline_blueprint,
    exercise_code_from_name,
    life_stage_guidance,
    performance_metrics,
    volume_status,
    weekly_muscle_volume,
)
from app.models.fitness_profile import FitnessProfile
from app.models.training import WorkoutLog
from app.models.user import User
from app.schemas.training import (
    AdvancedBlueprintRequest,
    FemaleAthleteGuidanceResponse,
    GenerateRequest,
    LifeStageGuidanceRequest,
    PerformanceSummaryRequest,
    ProgressionRequest,
    TrainingPlanResponse,
    WeeklyVolumeRequest,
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
    return base_life_stage_guidance(stage, postpartum_months)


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



@router.get("/weekly-volume/history")
def weekly_volume_history(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Calculate muscle volume from this user's completed/partial logs in the last 7 days."""
    start = date.today() - timedelta(days=6)
    logs = list(db.scalars(
        select(WorkoutLog).where(
            WorkoutLog.user_id == user.id,
            WorkoutLog.performed_on >= start,
            WorkoutLog.status.in_(("completed", "partial")),
        )
    ))
    sessions = []
    for log in logs:
        grouped = {}
        for result in log.results:
            code = exercise_code_from_name(result.exercise_name)
            if code is None:
                continue
            item = grouped.setdefault(code, {"exercise_code": code, "sets": 0, "efforts": []})
            if result.rpe is not None and result.rpe >= 6:
                item["sets"] += 1
                item["efforts"].append(result.rpe)
        exercises = [
            {
                "exercise_code": item["exercise_code"],
                "sets": item["sets"],
                "effort_rpe": sum(item["efforts"]) / len(item["efforts"]) if item["efforts"] else 0,
            }
            for item in grouped.values()
        ]
        sessions.append({"exercises": exercises})
    volume = weekly_muscle_volume(sessions)
    return {
        "period_start": start,
        "period_end": date.today(),
        "volume": volume,
        "notice": "Solo se contabilizan series registradas con RPE >= 6 y ejercicios reconocidos por la taxonomía; los nombres personalizados no reconocidos quedan fuera.",
    }


@router.get("/performance-summary/history")
def performance_history(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Build performance trends from persisted workout logs owned by the caller."""
    logs = list(db.scalars(
        select(WorkoutLog)
        .where(WorkoutLog.user_id == user.id, WorkoutLog.status.in_(("completed", "partial")))
        .order_by(WorkoutLog.performed_on)
    ))
    rows = []
    for log in logs:
        set_rpes = [x.rpe for x in log.results if x.rpe is not None]
        set_weights = [x.weight_kg for x in log.results if x.weight_kg is not None]
        set_reps = [x.reps for x in log.results if x.reps is not None]
        duration = log.duration_seconds or 0
        pace = (
            duration / (log.distance_meters / 1000)
            if duration > 0 and log.distance_meters and log.distance_meters > 0
            else None
        )
        rows.append({
            "duration_minutes": duration / 60,
            "session_rpe": log.session_rpe if log.session_rpe is not None else (sum(set_rpes) / len(set_rpes) if set_rpes else 0),
            "distance_meters": log.distance_meters,
            "duration_seconds": duration or None,
            "average_power_w": log.average_power_w,
            "average_pace_seconds_per_km": pace,
            "weight_kg": max(set_weights) if set_weights else None,
            "reps": max(set_reps) if set_reps else None,
        })
    return performance_metrics(rows)
