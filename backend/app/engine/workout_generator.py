"""Multi-discipline starter generator with explainable weekly periodization."""
from app.engine.advanced_training import periodization_week
from app.schemas.training import (
    PlanDayCreate,
    Prescription,
    SplitCreate,
    SplitDayCreate,
    TrainingPlanCreate,
    WorkoutCreate,
)

DAY_PATTERNS = {
    1: [1], 2: [1, 4], 3: [1, 3, 5],
    4: [1, 2, 4, 6], 5: [1, 2, 3, 5, 6], 6: [1, 2, 3, 4, 5, 6],
}

HYPERTROPHY_GOALS = {"muscle_gain", "hypertrophy", "ganancia_muscular", "hipertrofia"}
STRENGTH_GOALS = {"strength", "fuerza", "general_strength"}
ENDURANCE_GOALS = {"muscular_endurance", "resistencia_muscular"}


def _key(value):
    return (value or "general_fitness").strip().lower().replace(" ", "_")


def _scaled_sets(base, factor):
    return max(1, round(base * factor))


SPLIT_DAY_LABELS = {
    "full_body": lambda days: ["Full Body"] * days,
    "upper_lower": lambda days: ["Upper", "Lower", "Upper", "Lower"] + (["Full Body"] if days == 5 else []),
    "ppl": lambda days: ["Push", "Pull", "Legs"] * (days // 3),
    "arnold": lambda days: ["Chest & Back", "Shoulders & Arms", "Legs"] * 2,
    "bro_split": lambda days: ["Chest", "Back", "Shoulders", "Legs", "Arms"],
}


def resolve_split_type(request, fitness_level, goal):
    """Choose a split from weekly frequency and training experience."""
    requested = getattr(request, "split_type", "auto") or "auto"
    if request.discipline not in {"strength", "hypertrophy"}:
        if requested not in {"auto", "full_body"}:
            raise ValueError("Classic bodybuilding splits are only available for strength/hypertrophy plans")
        return "full_body"
    level = _key(fitness_level)
    advanced = level in {"advanced", "avanzado", "expert", "experto"}
    intermediate = level in {"intermediate", "intermedio"}
    beginner = level in {"beginner", "principiante", "novice", "novato"}
    if beginner and request.days_per_week > 4:
        raise ValueError("Beginners should start with no more than four strength sessions per week")
    if requested == "auto":
        if request.days_per_week <= 3:
            return "full_body"
        if request.days_per_week == 4:
            return "upper_lower"
        if request.days_per_week == 5:
            return "bro_split" if advanced and _key(goal) in HYPERTROPHY_GOALS else "upper_lower"
        if request.days_per_week == 6:
            return "arnold" if advanced and _key(goal) in HYPERTROPHY_GOALS else "ppl"
    valid_days = {
        "full_body": range(1, 4),
        "upper_lower": range(4, 6),
        "ppl": (3, 6),
        "arnold": (6,),
        "bro_split": (5,),
    }
    if requested not in valid_days or request.days_per_week not in valid_days[requested]:
        raise ValueError(f"Split {requested} is not compatible with {request.days_per_week} training days")
    if requested in {"arnold", "bro_split"} and not (advanced or intermediate):
        raise ValueError(f"Split {requested} requires intermediate or advanced experience")
    if requested == "ppl" and request.days_per_week == 6 and beginner:
        raise ValueError("A six-day PPL split requires intermediate or advanced experience")
    return requested


def split_day_labels(split_type, days_per_week):
    return SPLIT_DAY_LABELS[split_type](days_per_week)


def _exercise_matches_split(exercise, label):
    modality = (getattr(exercise, "modality", None) or "").lower()
    groups = {
        "push": {"horizontal_push", "vertical_push", "horizontal_adduction", "elbow_extension", "shoulder_abduction"},
        "pull": {"horizontal_pull", "vertical_pull", "elbow_flexion"},
        "legs": {"squat", "hinge", "unilateral_squat", "knee_flexion", "knee_extension", "hip_extension", "ankle_plantarflexion", "hip_abduction", "hip_adduction", "trunk_extension"},
        "upper": {"horizontal_push", "vertical_push", "horizontal_adduction", "horizontal_pull", "vertical_pull", "elbow_flexion", "elbow_extension", "shoulder_abduction"},
        "lower": {"squat", "hinge", "unilateral_squat", "knee_flexion", "knee_extension", "hip_extension", "ankle_plantarflexion", "hip_abduction", "hip_adduction", "trunk_extension"},
        "chest": {"horizontal_push", "horizontal_adduction"},
        "back": {"horizontal_pull", "vertical_pull"},
        "shoulders": {"vertical_push", "shoulder_abduction"},
        "arms": {"elbow_flexion", "elbow_extension"},
        "chest & back": {"horizontal_push", "horizontal_adduction", "horizontal_pull", "vertical_pull"},
        "shoulders & arms": {"vertical_push", "shoulder_abduction", "elbow_flexion", "elbow_extension"},
    }
    if label.lower() == "full body":
        return True
    return modality in groups.get(label.lower(), set())



def _prescribe(exercise, discipline, goal, beginner, minutes, week, weeks):
    dose = periodization_week(week, weeks, discipline, goal)
    factor = dose["volume_factor"]
    name = getattr(exercise, "name", "").lower()
    if discipline in {"strength", "hypertrophy"}:
        if _key(goal) in HYPERTROPHY_GOALS:
            sets, reps, rest = 2, 10, 120
            intensity = "RPE 7-8; 2-3 RIR"
            coaching = "Aim to finish each working set with 2–3 reps in reserve."
        elif _key(goal) in STRENGTH_GOALS:
            sets, reps, rest = 3, 5 if not beginner else 8, 150
            intensity = dose["intensity_target"]
            coaching = "Keep repetitions crisp; leave margin before technical failure."
        elif _key(goal) in ENDURANCE_GOALS:
            sets, reps, rest = 2, 15, 60
            intensity = "RPE 6-7; controlled repetitions"
            coaching = "Use a smooth tempo and stop before technique degrades."
        else:
            sets, reps, rest = 2, 10, 90
            intensity = dose["intensity_target"]
            coaching = "Use full comfortable range and controlled repetitions."
        if minutes <= 20:
            sets = 1
        return {
            "sets": (2 if week == 1 or dose["phase"] == "deload" else 3)
            if _key(goal) in HYPERTROPHY_GOALS and minutes > 20
            else _scaled_sets(sets, factor),
            "reps": reps, "rest_seconds": rest,
            "intensity": intensity,
            "progression": "Add clean reps first; increase load only after all sets are completed with target effort.",
            "notes": f"Week {week}: {dose['phase']}. {coaching}",
        }
    if discipline == "calisthenics":
        base = 3 if not beginner else 2
        return {
            "sets": _scaled_sets(base, factor),
            "reps": (5 if "pull-up" in name else 8) + (0 if dose["phase"] == "deload" else min(2, max(0, week - 1))),
            "rest_seconds": 120, "intensity": "RPE 6-8; 1-3 reps in reserve",
            "progression": "Change one lever at a time: assistance, leverage, range, reps or hold duration.",
            "notes": "Scale the movement to a technically clean variation. No forced reps or kipping unless the skill is specifically trained.",
        }
    if discipline == "weightlifting":
        return {
            "sets": _scaled_sets(4, factor),
            "reps": 2 if dose["phase"] in {"base", "deload", "taper"} else 3,
            "rest_seconds": 180, "intensity": dose["intensity_target"],
            "progression": "Add load only after repeated technically sound sessions; no automatic 1RM.",
            "notes": "Technical practice first. Stop the set when bar path, receiving position or balance degrades.",
        }
    if discipline == "power":
        return {
            "sets": _scaled_sets(3, factor), "reps": 3 if "jump" in name else 4,
            "rest_seconds": 150, "intensity": dose["intensity_target"],
            "progression": "Progress only while speed, height/distance and landing quality remain stable.",
            "notes": "Low-volume explosive work with full recovery. Stop before fatigue changes movement quality.",
        }
    if discipline == "cycling":
        if "warm-up" in name:
            seconds = min(600, max(300, minutes * 60 // 5))
            effort = "RPE 2-3; gradual warm-up"
        elif "endurance" in name:
            seconds = max(600, int(minutes * 60 * 0.55 * factor))
            effort = "Talk test; RPE 3-4"
        elif "tempo" in name:
            seconds = 180
            effort = "RPE 6; controlled tempo"
        elif "high-intensity" in name:
            seconds = 120
            effort = "RPE 8; hard but repeatable"
        elif "recovery" in name:
            seconds = 180
            effort = "RPE 1-2; very easy"
        else:
            seconds = min(300, max(180, minutes * 60 // 10))
            effort = "RPE 1-2; cool-down"
        return {
            "sets": _scaled_sets(3, factor) if "tempo" in name or "high-intensity" in name else None,
            "duration_seconds": seconds, "rest_seconds": 180 if "interval" in name or "tempo" in name else 0,
            "intensity": effort,
            "progression": "Extend time gradually; add intensity only after stable recovery.",
            "notes": f"Week {week}: {dose['phase']}. Personal power/HR zones require individual testing; KenFit does not invent FTP or threshold zones.",
        }
    if discipline == "running":
        seconds = min(minutes * 60, 900 if beginner else 1800)
        if dose["phase"] == "build":
            cue = "If symptom-free, progress toward 3 min easy running / 1 min walking."
        elif dose["phase"] in {"deload", "taper"}:
            cue = "Keep this week easy; add walk breaks and reduce impact if recovery is poor."
        else:
            cue = "Use easy run-walk intervals; walk breaks are always acceptable."
        return {
            "duration_seconds": int(seconds), "intensity": "Talk test; easy RPE 3-4",
            "progression": "Progress run intervals only when recovery and symptoms remain stable.",
            "notes": f"Week {week}: {dose['phase']}. {cue} Not a race-specific plan.",
        }
    if discipline == "endurance":
        seconds = min(minutes * 60, 1800)
        return {
            "duration_seconds": int(seconds * factor), "intensity": "Talk test; easy RPE 3-4",
            "progression": "Extend easy duration gradually; keep walk breaks when needed.",
            "notes": f"Week {week}: {dose['phase']}. Conversational aerobic work, not a race-specific plan.",
        }
    if discipline == "conditioning":
        return {
            "sets": _scaled_sets(5, factor), "duration_seconds": 30,
            "rest_seconds": 60, "intensity": "Repeatable RPE 6-7",
            "progression": "Add one interval or a small amount of work only if technique and recovery remain stable.",
            "notes": "Keep intervals repeatable; this is not an all-out test. Stop if technique deteriorates.",
        }
    if discipline == "hybrid":
        if "mobility" in name:
            return {
                "duration_seconds": 300, "rest_seconds": 0,
                "intensity": "Gentle, pain-free range",
                "progression": "Increase comfortable range gradually without forcing end range.",
                "notes": "Short mobility block within a hybrid session; not injury rehabilitation.",
            }
        if "conditioning" in name or "interval" in name:
            return {
                "sets": _scaled_sets(4, factor), "duration_seconds": 30,
                "rest_seconds": 45, "intensity": "Repeatable RPE 6-7",
                "progression": "Increase interval quality or duration gradually, not both at once.",
                "notes": "Keep efforts repeatable and stop before technique deteriorates.",
            }
        if "bike" in name or "run-walk" in name:
            return {
                "duration_seconds": int(600 * factor), "intensity": "Talk test; RPE 3-4",
                "progression": "Progress aerobic time separately from strength volume.",
                "notes": "Track endurance load separately; keep this block easy when strength quality is the priority.",
            }
        return {
            "sets": _scaled_sets(3, factor), "reps": 8, "rest_seconds": 90,
            "intensity": dose["intensity_target"],
            "progression": "Progress strength and aerobic components independently; avoid increasing both in the same week.",
            "notes": "Complete strength work with controlled technique before the easy aerobic block when strength is the main goal.",
        }
    if discipline == "mobility":
        return {
            "sets": 2, "duration_seconds": 30, "rest_seconds": 30,
            "intensity": "Gentle, pain-free range",
            "progression": "Increase comfortable range gradually without forcing end range.",
            "notes": "Slow, controlled movement. never force painful range; this is not injury rehabilitation.",
        }
    raise ValueError(f"Unsupported discipline: {discipline}")



def apply_secondary_goal_adjustments(values, exercise, primary_goal, secondary_goals):
    """Apply small, bounded accessory priorities without overriding the primary goal."""
    adjusted = dict(values)
    secondary = {_key(value) for value in (secondary_goals or [])}
    modality = getattr(exercise, "modality", None)

    compound_patterns = {
        "squat", "hinge", "horizontal_push", "horizontal_pull",
        "vertical_push", "vertical_pull",
    }
    accessory_patterns = {
        "elbow_flexion", "elbow_extension", "shoulder_abduction",
        "hip_abduction", "hip_adduction", "ankle_plantarflexion",
        "horizontal_adduction",
    }
    if "strength" in secondary and _key(primary_goal) not in STRENGTH_GOALS and modality in compound_patterns:
        adjusted["reps"] = 6
        adjusted["rest_seconds"] = 150
        adjusted["intensity"] = "RPE 7-8; 2-3 RIR, strength emphasis"
        adjusted["notes"] = "Prioridad secundaria de fuerza: conserva técnica y evita repeticiones forzadas."
    if "muscle_gain" in secondary and _key(primary_goal) not in HYPERTROPHY_GOALS and modality in accessory_patterns:
        adjusted["sets"] = min(4, (adjusted.get("sets") or 1) + 1)
        adjusted["reps"] = 10
        adjusted["rest_seconds"] = 90
        adjusted["notes"] = "Prioridad secundaria de hipertrofia: volumen accesorio moderado, sin llegar al fallo."
    return adjusted


def build_workouts(request, exercises, fitness_level, session_minutes=45, goal="general_fitness", week=1, split_type=None, secondary_goals=None, endurance_exercise=None):
    beginner = _key(fitness_level) in {"beginner", "principiante", "novice", "novato"}
    split_type = split_type or resolve_split_type(request, fitness_level, goal)
    labels = (
        split_day_labels(split_type, request.days_per_week)
        if request.discipline in {"strength", "hypertrophy"}
        else [f"{request.discipline.title()} {day + 1}" for day in range(request.days_per_week)]
    )
    total_weeks = getattr(request, "weeks", 4)
    selected = list(exercises)
    secondary = {_key(value) for value in (secondary_goals or [])}
    if not selected:
        raise ValueError("No suitable exercises are available for this discipline and equipment.")
    result = []
    for day in range(request.days_per_week):
        # Rotate the catalogue so each day is not an identical copy.
        if request.discipline == "hybrid":
            strength_names = {
                "Hybrid strength circuit squat",
                "Hybrid strength circuit row",
                "Hybrid bodyweight squat",
                "Hybrid incline push-up",
            }
            strength_block = [exercise for exercise in selected if exercise.name in strength_names][:2]
            aerobic_block = next((exercise for exercise in selected if exercise.name in {"Hybrid aerobic bike", "Hybrid run-walk"}), None)
            mobility_block = next((exercise for exercise in selected if exercise.name == "Hybrid mobility flow"), None)
            conditioning_block = next((exercise for exercise in selected if exercise.name == "Hybrid conditioning intervals"), None)
            day_exercises = strength_block + [
                exercise for exercise in (aerobic_block, mobility_block, conditioning_block)
                if exercise is not None
            ]
        elif request.discipline == "running":
            run_names = (
                ["Easy run", "Easy run", "Long easy run"]
                if beginner
                else ["Easy run", "Tempo run", "Long easy run", "Run intervals"]
            )
            selected_name = run_names[day % len(run_names)]
            day_exercises = [
                exercise
                for exercise in selected
                if getattr(exercise, "name", None) == selected_name
            ]
            if not day_exercises:
                day_exercises = selected[:1]
            elif day_exercises:
                labels[day] = selected_name
        elif request.discipline == "cycling":
            names = (
                ["Cycling aerobic warm-up", "Cycling endurance interval", "Cycling cool-down"]
                if day % 3 == 0
                else (
                    ["Cycling aerobic warm-up", "Cycling tempo interval", "Cycling recovery spin", "Cycling cool-down"]
                    if day % 3 == 1
                    else (
                        ["Cycling aerobic warm-up", "Cycling high-intensity interval", "Cycling recovery spin", "Cycling cool-down"]
                        if not beginner
                        else ["Cycling aerobic warm-up", "Cycling endurance interval", "Cycling recovery spin", "Cycling cool-down"]
                    )
                )
            )
            day_exercises = [exercise for name in names for exercise in selected if exercise.name == name]
        else:
            label = labels[day]
            pool = [exercise for exercise in selected if _exercise_matches_split(exercise, label)]
            if not pool:
                pool = selected
            rotated = pool[day % len(pool):] + pool[:day % len(pool)]
            count = min(len(rotated), 5 if request.discipline in {"strength", "hypertrophy"} else 4)
            day_exercises = rotated[:count]
        prescriptions = []
        for index, exercise in enumerate(day_exercises):
            values = {"exercise_id": exercise.id, "position": index + 1}
            values.update(_prescribe(
                exercise, request.discipline, goal, beginner, session_minutes, week, total_weeks
            ))
            values = apply_secondary_goal_adjustments(values, exercise, goal, secondary)
            prescriptions.append(Prescription(**values))
        if request.discipline in {"strength", "hypertrophy"} and secondary & {"endurance", "fat_loss"} and endurance_exercise is not None:
            prescriptions.append(Prescription(
                exercise_id=endurance_exercise.id,
                position=len(prescriptions) + 1,
                duration_seconds=min(600, max(300, session_minutes * 60 // 6)),
                rest_seconds=0,
                intensity="Talk test; easy RPE 3-4",
                notes="Bloque aeróbico complementario por objetivo secundario. Mantén un ritmo conversacional; no sustituye el trabajo de fuerza ni la planificación nutricional.",
                progression="Aumenta la duración gradualmente solo si la recuperación sigue estable.",
            ))
        result.append(WorkoutCreate(
            name=f"{labels[day]} · week {week} · session {day + 1}",
            discipline=request.discipline,
            description=f"Week {week} {periodization_week(week, total_weeks, request.discipline, goal)['phase']} session. Review and adjust to current ability.",
            exercises=prescriptions,
        ))
    return result


def build_split(request, workouts, split_type=None):
    if request.days_per_week not in DAY_PATTERNS:
        raise ValueError("Starter split supports 1–6 training days per week")
    split_type = split_type or getattr(request, "split_type", "auto")
    if split_type == "auto":
        split_type = resolve_split_type(request, "beginner", "general_fitness")
    labels = (
        split_day_labels(split_type, request.days_per_week)
        if request.discipline in {"strength", "hypertrophy"}
        else [
            workout.name.split(" · ", 1)[0]
            for workout in workouts
        ]
    )
    split_titles = {"full_body": "Full Body", "upper_lower": "Upper/Lower", "ppl": "Push/Pull/Legs", "arnold": "Arnold Split", "bro_split": "Bro Split"}
    split_name = (
        f"{split_titles[split_type]} · {request.days_per_week} días"
        if request.discipline in {"strength", "hypertrophy"}
        else f"{request.discipline.title()} · {request.days_per_week} días"
    )
    return SplitCreate(
        name=split_name,
        description=(
            f"Distribución {split_titles[split_type]}: {', '.join(labels)}. "
            "La selección de ejercicios y las prescripciones se ajustan según objetivo, nivel, equipo, "
            "frecuencia y duración de sesión. Revisa el volumen antes de ejecutar el plan."
        ),
        cycle_days=7,
        days=[
            SplitDayCreate(day=d, workout_id=w.id, label=label)
            for d, w, label in zip(DAY_PATTERNS[request.days_per_week], workouts, labels)
        ],
    )


def build_plan(request, split, goal, weekly_workouts=None, secondary_goals=None):
    weekly_workouts = weekly_workouts or [None] * request.weeks
    schedule = []
    for week in range(1, request.weeks + 1):
        dose = periodization_week(week, request.weeks, request.discipline, goal)
        workouts = weekly_workouts[week - 1]
        day_workouts = workouts if workouts is not None else [
            type("WorkoutRef", (), {"id": d.workout_id}) for d in split.days
        ]
        for day_number, workout in zip(DAY_PATTERNS[request.days_per_week], day_workouts):
            schedule.append(PlanDayCreate(
                week=week, day=day_number, workout_id=workout.id, phase=dose["phase"]
            ))
    description = (
        "Weekly periodization with discipline-specific prescriptions. Load targets are "
        "RPE/talk-test based unless personal test data exists; this is a starter template, "
        "not a competition plan or clinical prescription."
    )
    secondary = sorted({_key(value) for value in (secondary_goals or [])})
    if secondary:
        description += f" Secondary priorities: {', '.join(secondary)}. These are supplementary to the primary goal."
    return TrainingPlanCreate(
        name=f"{request.weeks}-week {request.discipline} periodized starter",
        description=description, weeks=request.weeks, goal=goal,
        split_id=split.id, schedule=schedule,
    )
