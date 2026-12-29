from fastapi import HTTPException
from sqlalchemy import select

from app.engine.progression import suggest
from app.engine.workout_generator import build_plan, build_split, build_workouts, resolve_split_type
from app.models.exercise import Exercise
from app.models.fitness_profile import FitnessProfile
from app.models.training import Split, TrainingPlan, Workout, WorkoutLog
from app.repositories.content import list_content
from app.services.training import create_content, user_record

DISCIPLINE_EXERCISES = {
    "strength": ["Bodyweight squat", "Incline push-up", "Glute bridge", "Bird dog"],
    "hypertrophy": ["Bodyweight squat", "Incline push-up", "Glute bridge", "Bird dog"],
    "running": ["Easy run", "Tempo run", "Run intervals", "Long easy run"],
    "endurance": ["Endurance aerobic interval", "Endurance long interval"],
    "mobility": ["Hip mobility", "Shoulder mobility", "Thoracic rotation", "Ankle mobility", "Hip flexor mobility"],
    "cycling": ["Cycling aerobic warm-up", "Cycling endurance interval", "Cycling tempo interval", "Cycling high-intensity interval", "Cycling recovery spin", "Cycling cool-down"],
    "calisthenics": ["Push-up", "Calisthenics bodyweight squat", "Hollow body hold", "Bulgarian split squat", "Ring row", "Parallel bar dip", "Hanging knee raise"],
    "weightlifting": ["Snatch technique from hang", "Clean technique from hang", "Jerk footwork drill", "Front squat"],
    "power": ["Countermovement jump", "Broad jump"],
    "conditioning": ["Shuttle run intervals", "Mountain climber intervals", "Burpee step-back intervals"],
    "hybrid": ["Hybrid strength circuit squat", "Hybrid strength circuit row", "Hybrid aerobic bike", "Hybrid run-walk", "Hybrid bodyweight squat", "Hybrid incline push-up", "Hybrid mobility flow", "Hybrid conditioning intervals"],
}

EQUIPMENT_ALIASES = {
    "bike": {"bike", "bicycle", "indoor_bike", "stationary_bike"},
    "barbell": {"barbell", "barra", "olympic_bar"},
    "rower": {"rower", "rowing_machine"},
    "air_bike": {"air_bike", "assault_bike"},
    "medicine_ball": {"medicine_ball", "med_ball"},
    "pullup_bar": {"pullup_bar", "pull_up_bar"},
    "machine": {"machine", "gym_machine", "selectorized_machine"},
    "cable": {"cable", "cable_machine", "pulley"},
    "dumbbell": {"dumbbell", "dumbbells", "mancuerna", "mancuernas"},
    "resistance_band": {
        "resistance_band",
        "resistance_bands",
        "band",
        "bands",
        "elastic_band",
        "bandas_elasticas",
    },
}


def _normalized_equipment(values):
    normalized = {value.strip().lower().replace(" ", "_") for value in (values or [])}
    for canonical, aliases in EQUIPMENT_ALIASES.items():
        if normalized & aliases:
            normalized.add(canonical)
    if "gym_only" in normalized:
        normalized.update({"machine", "cable", "barbell", "dumbbell", "kettlebell", "bench", "smith_machine"})
    return normalized | {"bodyweight", "none"}


def generate(db, request, user_id):
    profile = db.scalar(select(FitnessProfile).where(FitnessProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(409, "Create a fitness profile first")

    discipline = request.discipline or profile.preferred_discipline
    if discipline not in DISCIPLINE_EXERCISES:
        raise HTTPException(422, "Unsupported starter discipline")

    from app.schemas.training import GenerateRequest

    request = GenerateRequest(
        days_per_week=request.days_per_week or profile.days_per_week,
        weeks=request.weeks,
        equipment=request.equipment if request.equipment is not None else profile.available_equipment,
        discipline=discipline,
        split_type=request.split_type,
    )
    if discipline in {"power", "weightlifting"} and request.days_per_week > 4:
        raise HTTPException(422, "Technical/power starter supports at most 4 days per week")
    try:
        split_type = resolve_split_type(request, profile.fitness_level, profile.goal)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    equipment = _normalized_equipment(request.equipment)
    available = list_content(db, Exercise, user_id, limit=200)
    exercise_names = DISCIPLINE_EXERCISES[discipline]
    missing = []
    if discipline in {"strength", "hypertrophy"}:
        candidates = [
            exercise for exercise in available
            if exercise.source == "SYSTEM"
            and exercise.discipline in ({"strength", "hypertrophy"} if discipline == "hypertrophy" else {"strength"})
            and (exercise.equipment or "none").strip().lower().replace(" ", "_") in equipment
            and not ("gym_only" in equipment and (exercise.equipment or "none").strip().lower().replace(" ", "_") in {"bodyweight", "none"})
        ]
        selected = candidates
        if not selected:
            raise HTTPException(422, "No suitable strength exercises are available for your equipment")
    if discipline in {"strength", "hypertrophy"} and "gym_only" in equipment:
        exercise_names = [
            "Leg press",
            "Chest press machine",
            "Seated row machine",
            "Seated leg curl",
            "Lat pulldown",
            "Shoulder press machine",
            "Leg extension",
            "Pec deck",
            "Seated cable row",
            "Assisted pull-up machine",
            "Cable face pull",
            "Cable triceps pushdown",
            "Cable biceps curl",
            "Hip abduction machine",
            "Hip adduction machine",
            "Calf raise machine",
            "Back extension machine",
        ]
    candidates = [
        exercise for exercise in available
        if (exercise.discipline == discipline or (discipline == "hypertrophy" and exercise.discipline == "strength"))
        and (exercise.equipment or "none").strip().lower().replace(" ", "_") in equipment
        and exercise.source == "SYSTEM"
    ]
    if discipline not in {"strength", "hypertrophy"}:
        selected = []
        missing = []
        optional_exercises = {
            "Ring row", "Parallel bar dip", "Hanging knee raise",
            "Hybrid strength circuit squat", "Hybrid strength circuit row",
            "Hybrid aerobic bike",
        }
        for name in exercise_names:
            match = next((exercise for exercise in candidates if exercise.name == name), None)
            if match is None:
                if name not in optional_exercises:
                    missing.append(name)
            else:
                selected.append(match)
    if missing:
        required = sorted({
            next((x.equipment for x in available if x.name == name and x.discipline == discipline), "required equipment")
            for name in missing
        })
        raise HTTPException(
            422,
            f"Insufficient catalog/equipment for {discipline}. Add: {', '.join(required)}. "
            "You can still create a custom workout.",
        )

    secondary_goals = profile.secondary_goals or []
    endurance_exercise = None
    if discipline in {"strength", "hypertrophy"} and set(secondary_goals) & {"endurance", "fat_loss"}:
        endurance_exercise = next((
            exercise for exercise in available
            if exercise.source == "SYSTEM"
            and exercise.discipline == "endurance"
            and exercise.name == "Endurance aerobic interval"
            and (exercise.equipment or "none").strip().lower().replace(" ", "_") in equipment
        ), None)
    weekly_workouts = []
    try:
        for week in range(1, request.weeks + 1):
            week_workouts = [
                create_content(db, Workout, data, user_id, commit=False)
                for data in build_workouts(
                    request, selected, profile.fitness_level,
                    profile.session_minutes, profile.goal, week=week,
                    split_type=split_type,
                    secondary_goals=secondary_goals,
                    endurance_exercise=endurance_exercise,
                )
            ]
            weekly_workouts.append(week_workouts)
        split = create_content(
            db, Split, build_split(
                request, weekly_workouts[0],
                split_type,
            ), user_id, commit=False
        )
        plan = create_content(
            db, TrainingPlan,
            build_plan(request, split, profile.goal, weekly_workouts, secondary_goals),
            user_id, commit=False,
        )
        db.commit()
        db.refresh(plan)
        return plan
    except Exception:
        db.rollback()
        raise


def progression(db, log_id, user_id):
    return suggest(user_record(db, WorkoutLog, log_id, user_id))
