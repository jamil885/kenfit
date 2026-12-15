"""Conservative starter templates built from the available exercise catalogue.

Templates use short machine-readable prescription cues because the current
schema bounds intensity/progression fields. Longer coaching instructions live
in notes. Unsupported modalities are rejected instead of receiving a fake plan.
"""

from app.schemas.training import (
    PlanDayCreate,
    Prescription,
    SplitCreate,
    SplitDayCreate,
    TrainingPlanCreate,
    WorkoutCreate,
)

DAY_PATTERNS = {
    1: [1],
    2: [1, 4],
    3: [1, 3, 5],
    4: [1, 2, 4, 6],
    5: [1, 2, 3, 5, 6],
    6: [1, 2, 3, 4, 5, 6],
}

HYPERTROPHY_GOALS = {
    "muscle_gain", "hypertrophy", "ganancia_muscular", "hipertrofia",
}
ENDURANCE_GOALS = {"muscular_endurance", "resistencia_muscular"}
STRENGTH_GOALS = {"strength", "fuerza", "general_strength"}


def _goal_key(goal):
    return (goal or "general_fitness").strip().lower().replace(" ", "_")


def _strength_targets(goal, beginner, session_minutes):
    """Bodyweight-compatible starting prescription; never invent a %1RM."""
    goal_key = _goal_key(goal)
    sets = 1 if session_minutes < 20 else (2 if beginner else 3)

    if goal_key in HYPERTROPHY_GOALS:
        return {
            "sets": sets,
            "reps": 10,
            "rest_seconds": 120,
            "intensity": "RPE 7–8; 2–3 RIR",
            "progression": "Double progression; add load after target reps",
            "notes": (
                "Use controlled repetitions and stop with approximately 2–3 reps "
                "in reserve. Increase repetitions within the target range before "
                "adding external load or selecting a harder variation."
            ),
        }
    if goal_key in ENDURANCE_GOALS:
        return {
            "sets": sets,
            "reps": 15,
            "rest_seconds": 60,
            "intensity": "Steady; technique first",
            "progression": "Add clean reps before harder variations",
            "notes": "Avoid forced failure; preserve repeatable technique throughout each set.",
        }
    if goal_key in STRENGTH_GOALS:
        return {
            "sets": sets,
            "reps": 8,
            "rest_seconds": 150,
            "intensity": "RPE 7–8; 2–3 RIR",
            "progression": "Progress variation after all reps are controlled",
            "notes": (
                "Choose a bodyweight variation that leaves approximately 2–3 reps "
                "in reserve. This starter does not estimate 1RM or prescribe a "
                "percentage of maximal load."
            ),
        }
    return {
        "sets": sets,
        "reps": 10,
        "rest_seconds": 90,
        "intensity": "Moderate; leave reps in reserve",
        "progression": "Improve clean reps before adding difficulty",
        "notes": "Use a repeatable effort and adjust the variation to current ability.",
    }


def build_workouts(request, exercises, fitness_level, session_minutes=45, goal="general_fitness"):
    beginner = (fitness_level or "").strip().lower() in (
        "beginner", "principiante", "novice", "novato",
    )
    result = []

    for day in range(request.days_per_week):
        prescriptions = []
        for index, exercise in enumerate(exercises):
            values = {"exercise_id": exercise.id, "position": index + 1}

            if request.discipline == "strength":
                values.update(_strength_targets(goal, beginner, session_minutes))
            elif request.discipline == "running":
                duration = min(session_minutes * 60, 900 if beginner else 1800)
                values.update(
                    duration_seconds=duration,
                    intensity="Talk test; easy RPE 3–4",
                    progression="Extend duration only after comfortable recovery",
                    notes=(
                        "Easy aerobic starter only. Keep a conversational pace; "
                        "walk breaks are acceptable. This is not an interval, tempo, "
                        "long-run or race-specific program."
                    ),
                )
            elif request.discipline == "mobility":
                values.update(
                    sets=2,
                    duration_seconds=30,
                    rest_seconds=30,
                    intensity="Gentle, pain-free range",
                    progression="Increase comfortable range gradually",
                    notes="Move slowly and under control; never force painful end ranges.",
                )
            else:
                raise ValueError(f"Unsupported starter discipline: {request.discipline}")

            prescriptions.append(Prescription(**values))

        result.append(
            WorkoutCreate(
                name=f"{request.discipline.title()} – session {day + 1}",
                discipline=request.discipline,
                description=(
                    "Starter session. Begin with an easy warm-up, use controlled "
                    "technique, and stop if you experience pain, dizziness or unusual symptoms."
                ),
                exercises=prescriptions,
            )
        )

    return result


def build_split(request, workouts):
    if request.days_per_week not in DAY_PATTERNS:
        raise ValueError("Starter split supports 1–6 training days per week")
    return SplitCreate(
        name=f"{request.discipline.title()} {request.days_per_week} days",
        cycle_days=7,
        days=[
            SplitDayCreate(day=d, workout_id=w.id)
            for d, w in zip(DAY_PATTERNS[request.days_per_week], workouts)
        ],
    )


def build_plan(request, split, goal):
    if request.discipline == "running":
        description = (
            "Easy-aerobic starter only. The current catalogue does not contain "
            "tempo runs, intervals, long runs or race-specific progression; "
            "do not treat this as a complete running-performance plan."
        )
    elif request.discipline == "mobility":
        description = (
            "Short general mobility starter using the available catalogue. "
            "It is not injury rehabilitation or a comprehensive mobility assessment."
        )
    else:
        description = (
            "Full-body starter based on the current limited bodyweight catalogue. "
            "It does not yet cover every major movement pattern or provide "
            "individualized loading from a strength assessment."
        )

    return TrainingPlanCreate(
        name=f"{request.weeks}-week {request.discipline} starter",
        description=description,
        weeks=request.weeks,
        goal=goal,
        split_id=split.id,
        schedule=[
            PlanDayCreate(week=week, day=d.day, workout_id=d.workout_id, phase="base")
            for week in range(1, request.weeks + 1)
            for d in split.days
        ],
    )
