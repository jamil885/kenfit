"""Conservative starter templates built from the available exercise catalogue.

These templates are deliberately narrow: they are not a substitute for a
coach-led sport-specific plan, clinical exercise prescription or a validated
fitness assessment. Unsupported exercise modalities must not be fabricated.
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
    "muscle_gain",
    "hypertrophy",
    "ganancia_muscular",
    "hipertrofia",
}
ENDURANCE_GOALS = {"muscular_endurance", "resistencia_muscular"}
STRENGTH_GOALS = {"strength", "fuerza", "general_strength"}


def _goal_key(goal):
    return (goal or "general_fitness").strip().lower().replace(" ", "_")


def _strength_targets(goal, beginner, session_minutes):
    """Return a simple resistance prescription, not an estimated %1RM."""
    goal_key = _goal_key(goal)
    if session_minutes < 20:
        sets = 1
    else:
        sets = 2 if beginner else 3

    if goal_key in HYPERTROPHY_GOALS:
        return {
            "sets": sets,
            "reps": 10,
            "rest_seconds": 120,
            "intensity": "Controlled repetitions; stop with about 2–3 reps in reserve.",
            "progression": (
                "Double progression: first improve clean repetitions; only then "
                "consider a harder variation or external load."
            ),
        }
    if goal_key in ENDURANCE_GOALS:
        return {
            "sets": sets,
            "reps": 15,
            "rest_seconds": 60,
            "intensity": "Steady effort; preserve technique and avoid forced failure.",
            "progression": "Increase clean repetitions before changing exercise difficulty.",
        }
    if goal_key in STRENGTH_GOALS:
        return {
            "sets": sets,
            "reps": 8,
            "rest_seconds": 150,
            "intensity": (
                "Bodyweight base-strength work; choose a variation that leaves "
                "about 2–3 reps in reserve."
            ),
            "progression": (
                "Progress the exercise variation only after all repetitions are "
                "controlled and recovery is adequate."
            ),
        }
    return {
        "sets": sets,
        "reps": 10,
        "rest_seconds": 90,
        "intensity": "Moderate, controlled effort; leave repetitions in reserve.",
        "progression": "Improve clean repetitions before increasing difficulty.",
    }


def build_workouts(request, exercises, fitness_level, session_minutes=45, goal="general_fitness"):
    beginner = (fitness_level or "").strip().lower() in (
        "beginner",
        "principiante",
        "novice",
        "novato",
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
                    intensity=(
                        "Easy conversational pace (talk test; approximately RPE 3–4/10). "
                        "Walk breaks are acceptable."
                    ),
                    progression=(
                        "Keep the effort conversational. Do not increase duration "
                        "until the current sessions feel comfortable and recovery is good."
                    ),
                )
            elif request.discipline == "mobility":
                values.update(
                    sets=2,
                    duration_seconds=30,
                    rest_seconds=30,
                    intensity="Gentle, controlled range; never force painful end ranges.",
                    progression="Increase comfortable range gradually; do not force a stretch.",
                )
            else:
                raise ValueError(f"Unsupported starter discipline: {request.discipline}")

            prescriptions.append(Prescription(**values))

        description = (
            "Starter session. Begin with a brief easy warm-up, use controlled technique, "
            "and stop if you experience pain, dizziness or unusual symptoms."
        )
        result.append(
            WorkoutCreate(
                name=f"{request.discipline.title()} – session {day + 1}",
                discipline=request.discipline,
                description=description,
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
