"""Evidence-informed multi-sport programming primitives for KenFit.

The module is deliberately pure: services can compose these prescriptions with
owned Exercise records and persist them through the existing Workout/Plan models.
It does not diagnose, clear athletes for sport, or replace clinical care.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from statistics import mean
from typing import Iterable

SUPPORTED_DISCIPLINES = {
    "strength", "running", "mobility", "cycling", "calisthenics",
    "weightlifting", "power", "endurance", "conditioning", "hybrid",
}

# Primary muscles receive 1 effective set; secondary muscles receive 0.5.
# Exercise taxonomy is kept separate from the relational Exercise records so
# seed/import tools can use the same stable codes.
EXERCISE_CATALOG = {
    "goblet_squat": ("strength", "squat", ("quadriceps", "glutes"), ("core",)),
    "bodyweight_squat": ("strength", "squat", ("quadriceps", "glutes"), ("core",)),
    "split_squat": ("strength", "single_leg", ("quadriceps", "glutes"), ("hamstrings", "core")),
    "romanian_deadlift": ("strength", "hinge", ("hamstrings", "glutes"), ("back", "core")),
    "glute_bridge": ("strength", "hinge", ("glutes",), ("hamstrings", "core")),
    "hip_thrust": ("strength", "hinge", ("glutes",), ("hamstrings",)),
    "push_up": ("strength", "horizontal_push", ("chest",), ("triceps", "shoulders", "core")),
    "incline_push_up": ("strength", "horizontal_push", ("chest",), ("triceps", "shoulders", "core")),
    "bird_dog": ("strength", "anti_rotation", ("core",), ("glutes", "shoulders")),
    "dumbbell_bench_press": ("strength", "horizontal_push", ("chest",), ("triceps", "shoulders")),
    "overhead_press": ("strength", "vertical_push", ("shoulders",), ("triceps", "core")),
    "one_arm_row": ("strength", "horizontal_pull", ("back",), ("biceps", "rear_delts")),
    "lat_pulldown": ("strength", "vertical_pull", ("back",), ("biceps",)),
    "pull_up": ("calisthenics", "vertical_pull", ("back",), ("biceps", "core")),
    "inverted_row": ("calisthenics", "horizontal_pull", ("back",), ("biceps", "rear_delts")),
    "plank": ("strength", "anti_extension", ("core",), ("shoulders",)),
    "dead_bug": ("strength", "anti_extension", ("core",), ()),
    "calf_raise": ("strength", "ankle", ("calves",), ()),
    "box_jump": ("power", "jump", ("quadriceps", "glutes", "calves"), ("core",)),
    "broad_jump": ("power", "jump", ("glutes", "quadriceps", "calves"), ("core",)),
    "kettlebell_swing": ("power", "hinge", ("glutes", "hamstrings"), ("back", "core")),
    "clean_pull": ("weightlifting", "pull", ("glutes", "quadriceps", "back"), ("hamstrings", "traps")),
    "hang_power_clean": ("weightlifting", "olympic_lift", ("glutes", "quadriceps", "back"), ("hamstrings", "traps", "core")),
    "snatch_pull": ("weightlifting", "olympic_lift", ("glutes", "quadriceps", "back"), ("hamstrings", "traps")),
    "front_squat": ("weightlifting", "squat", ("quadriceps", "glutes"), ("core", "back")),
    "easy_ride": ("cycling", "aerobic", (), ()),
    "tempo_ride": ("cycling", "tempo", (), ()),
    "threshold_intervals": ("cycling", "threshold", (), ()),
    "vo2_intervals": ("cycling", "vo2", (), ()),
    "easy_run": ("running", "aerobic", (), ()),
    "mobility_flow": ("mobility", "mobility", (), ()),
    "bike_sprint": ("cycling", "sprint", (), ()),
    "burpee": ("conditioning", "full_body", ("quadriceps", "chest", "shoulders"), ("core",)),
    "rower_interval": ("conditioning", "ergometer", (), ()),
    "farmer_carry": ("conditioning", "carry", ("traps", "core"), ("forearms",)),
    "barbell_back_squat": ("strength", "squat", ("quadriceps", "glutes"), ("hamstrings", "core")),
    "barbell_bench_press": ("strength", "horizontal_push", ("chest",), ("shoulders", "triceps")),
    "conventional_deadlift": ("strength", "hinge", ("hamstrings", "glutes"), ("back", "core")),
    "dumbbell_incline_press": ("strength", "horizontal_push", ("chest",), ("shoulders", "triceps")),
    "dumbbell_lateral_raise": ("strength", "shoulder_abduction", ("shoulders",), ("traps",)),
    "resistance_band_row": ("strength", "horizontal_pull", ("back",), ("biceps", "shoulders")),
    "prone_w_raise": ("strength", "horizontal_pull", ("back",), ("shoulders",)),
    "ring_row": ("calisthenics", "horizontal_pull", ("back",), ("biceps", "shoulders")),
    "parallel_bar_dip": ("calisthenics", "vertical_push", ("triceps", "chest"), ("shoulders",)),
    "hanging_knee_raise": ("calisthenics", "trunk_flexion", ("core",), ("glutes",)),
    "tempo_run": ("running", "tempo", (), ()),
    "run_intervals": ("running", "intervals", (), ()),
    "long_easy_run": ("running", "long_run", (), ()),
    "thoracic_rotation": ("mobility", "rotation", ("back",), ("core",)),
    "ankle_mobility": ("mobility", "ankle", ("calves",), ("quadriceps",)),
    "hip_flexor_mobility": ("mobility", "hip", ("glutes",), ("core",)),
    "endurance_long_interval": ("endurance", "aerobic", (), ()),
    "hybrid_mobility_flow": ("hybrid", "mobility", (), ()),
    "hybrid_conditioning_intervals": ("hybrid", "interval", ("quadriceps", "chest"), ("shoulders", "core")),
}

MUSCLE_GROUPS = tuple(sorted({
    muscle
    for values in EXERCISE_CATALOG.values()
    for muscle in (*values[2], *values[3])
}))

DISCIPLINE_EXERCISES = {
    "strength": ["goblet_squat", "bodyweight_squat", "barbell_back_squat", "barbell_bench_press", "conventional_deadlift", "dumbbell_incline_press", "dumbbell_lateral_raise", "resistance_band_row", "prone_w_raise"],
    "running": ["easy_run", "tempo_run", "run_intervals", "long_easy_run"],
    "endurance": ["endurance_long_interval"],
    "mobility": ["mobility_flow", "thoracic_rotation", "ankle_mobility", "hip_flexor_mobility"],
    "cycling": ["easy_ride", "tempo_ride", "threshold_intervals", "vo2_intervals", "bike_sprint"],
    "calisthenics": ["bodyweight_squat", "split_squat", "push_up", "inverted_row", "pull_up", "ring_row", "parallel_bar_dip", "hanging_knee_raise", "plank", "dead_bug"],
    "weightlifting": ["front_squat", "hang_power_clean", "clean_pull", "snatch_pull"],
    "power": ["box_jump", "broad_jump", "kettlebell_swing", "farmer_carry"],
    "conditioning": ["burpee", "rower_interval", "farmer_carry", "goblet_squat"],
    "hybrid": ["goblet_squat", "romanian_deadlift", "push_up", "one_arm_row", "easy_ride", "rower_interval", "hybrid_mobility_flow", "hybrid_conditioning_intervals"],
}

@dataclass(frozen=True)
class PeriodizationWeek:
    week: int
    phase: str
    set_multiplier: float
    effort_rpe: float
    progression_note: str


def periodize(weeks: int, goal: str = "general_fitness") -> list[PeriodizationWeek]:
    """Create a conservative 4-week mesocycle pattern repeated as needed.

    Deloads are scheduled every fourth week; this is a practical template,
    not a claim that fixed deload timing is universally superior.
    """
    if not 1 <= weeks <= 52:
        raise ValueError("weeks must be between 1 and 52")
    key = goal.strip().lower().replace(" ", "_")
    effort = 8.0 if key in {"strength", "hypertrophy", "muscle_gain"} else 7.0
    pattern = [
        ("accumulation", 0.90, effort - 1.0, "Establish repeatable technique and baseline volume."),
        ("build", 1.00, effort, "Add a small amount of work only if recovery and execution remain good."),
        ("intensification", 1.05, effort + 0.5, "Increase specificity or load modestly; do not add load and volume aggressively together."),
        ("deload", 0.60, max(5.0, effort - 2.0), "Reduce volume and keep movement quality; reassess readiness."),
    ]
    return [
        PeriodizationWeek(i, *pattern[(i - 1) % 4])
        for i in range(1, weeks + 1)
    ]


def weekly_muscle_volume(sessions: Iterable[dict]) -> dict[str, float]:
    """Sum effective hard sets by muscle across sessions.

    Session shape: {exercises:[{exercise_code, sets, effort_rpe?}]}.
    Only sets at RPE >= 6 count; primary=1.0 and secondary=0.5.
    """
    totals: dict[str, float] = defaultdict(float, {muscle: 0.0 for muscle in MUSCLE_GROUPS})
    for session in sessions:
        for item in session.get("exercises", []):
            code = item.get("exercise_code")
            taxonomy = EXERCISE_CATALOG.get(code)
            if not taxonomy:
                continue
            sets = max(0, int(item.get("sets") or 0))
            rpe = float(item.get("effort_rpe", 7))
            if rpe < 6:
                continue
            _, _, primary, secondary = taxonomy
            for muscle in primary:
                totals[muscle] += sets
            for muscle in secondary:
                totals[muscle] += sets * 0.5
    return {k: round(v, 1) for k, v in sorted(totals.items())}


def volume_status(volume: dict[str, float], goal: str) -> dict[str, dict]:
    """Contextual volume flags, not universal target prescriptions."""
    target = 10.0 if goal in {"hypertrophy", "muscle_gain", "hipertrofia"} else 6.0
    return {
        muscle: {
            "effective_sets": sets,
            "reference_target": target,
            "status": "low" if sets < target * 0.6 else "within_reference" if sets <= target * 1.5 else "high",
            "notice": "Interpret with training age, effort, exercise overlap, pain and recovery; this is not a medical threshold.",
        }
        for muscle, sets in volume.items()
    }


def cycling_session(kind: str, level: str = "beginner", available_minutes: int = 45) -> dict:
    """Structured cycling sessions using RPE/talk-test, without guessed FTP."""
    if available_minutes < 20:
        raise ValueError("Cycling sessions require at least 20 minutes")
    beginner = level.lower() in {"beginner", "principiante", "novice"}
    warmup = 8 if beginner else 10
    cooldown = 5
    work = max(5, available_minutes - warmup - cooldown)
    prescriptions = {
        "endurance": {"main": [{"minutes": work, "effort": "RPE 3-4; conversational", "recovery_minutes": 0}], "focus": "Aerobic base"},
        "tempo": {"main": [{"minutes": max(3, work // 2), "effort": "RPE 6; controlled hard", "recovery_minutes": 3}, {"minutes": max(3, work // 2), "effort": "RPE 6; controlled hard", "recovery_minutes": 0}], "focus": "Sustainable tempo"},
        "threshold": {"main": [{"repeats": 3 if beginner else 4, "work_minutes": 4 if beginner else 6, "effort": "RPE 7-8; hard but repeatable", "recovery_minutes": 3}], "focus": "Threshold development"},
        "vo2": {"main": [{"repeats": 4 if beginner else 5, "work_minutes": 2 if beginner else 3, "effort": "RPE 8-9; high but controlled", "recovery_minutes": 3}], "focus": "High aerobic power"},
        "sprint": {"main": [{"repeats": 4, "work_seconds": 10, "effort": "Fast, technically controlled", "recovery_minutes": 3}], "focus": "Neuromuscular sprint quality"},
    }
    if kind not in prescriptions:
        raise ValueError("kind must be endurance, tempo, threshold, vo2 or sprint")
    return {"discipline": "cycling", "warmup_minutes": warmup, **prescriptions[kind], "cooldown_minutes": cooldown, "progression": "Increase one variable at a time after repeatable completion and normal recovery; no FTP zones without a valid test."}


def calisthenics_session(level: str = "beginner") -> list[dict]:
    beginner = level.lower() in {"beginner", "principiante", "novice"}
    sets = 2 if beginner else 3
    return [
        {"exercise_code": "bodyweight_squat", "sets": sets, "reps": "8-12", "regression": "box squat", "progression": "split squat or slower eccentric"},
        {"exercise_code": "push_up", "sets": sets, "reps": "6-12", "regression": "incline push-up", "progression": "lower incline then full push-up"},
        {"exercise_code": "inverted_row", "sets": sets, "reps": "6-12", "regression": "more upright body angle", "progression": "more horizontal body angle"},
        {"exercise_code": "glute_bridge", "sets": sets, "reps": "10-15", "regression": "shorter range", "progression": "single-leg bridge"},
        {"exercise_code": "plank", "sets": sets, "duration_seconds": 20 if beginner else 30, "regression": "kneeling plank", "progression": "longer lever; stop before trunk position fails"},
    ]


def weightlifting_session(level: str = "beginner") -> list[dict]:
    """Technique-first Olympic lifting session; no unsupervised max attempts."""
    beginner = level.lower() in {"beginner", "principiante", "novice"}
    return [
        {"exercise_code": "front_squat", "sets": 3 if beginner else 4, "reps": 3 if beginner else 4, "effort": "RPE 6-7"},
        {"exercise_code": "clean_pull", "sets": 3, "reps": 3, "effort": "RPE 6-7; crisp technique"},
        {"exercise_code": "hang_power_clean", "sets": 4 if beginner else 5, "reps": 2, "effort": "RPE 5-7; stop when speed or positions deteriorate"},
        {"exercise_code": "snatch_pull", "sets": 3, "reps": 3, "effort": "RPE 6"},
    ]


def power_session(level: str = "beginner") -> list[dict]:
    beginner = level.lower() in {"beginner", "principiante", "novice"}
    return [
        {"exercise_code": "box_jump", "sets": 3, "reps": 3 if beginner else 4, "rest_seconds": 120, "quality_rule": "Stop when jump height or landing quality declines."},
        {"exercise_code": "broad_jump", "sets": 3, "reps": 3, "rest_seconds": 120, "quality_rule": "Reset between reps; no conditioning-style fatigue."},
        {"exercise_code": "kettlebell_swing", "sets": 3, "reps": 6 if beginner else 8, "rest_seconds": 90, "quality_rule": "Explosive hip hinge; stop if technique changes."},
    ]


def conditioning_session(level: str = "beginner", minutes: int = 25) -> dict:
    if minutes < 12:
        raise ValueError("conditioning session must be at least 12 minutes")
    beginner = level.lower() in {"beginner", "principiante", "novice"}
    rounds = 3 if beginner else 4
    return {"discipline": "conditioning", "warmup_minutes": 5, "rounds": rounds, "work_seconds": 30 if beginner else 40, "recovery_seconds": 60 if beginner else 40, "stations": ["rower_interval", "farmer_carry", "goblet_squat"], "cooldown_minutes": 4, "rule": "Keep technique stable; avoid stacking maximal-intensity conditioning on consecutive days."}


def hybrid_week(days: int = 4) -> list[dict]:
    """Separates hard lower-body endurance and strength exposures."""
    if days not in {3, 4, 5, 6}:
        raise ValueError("hybrid weeks support 3-6 days")
    templates = [
        {"day": 1, "focus": "strength_lower", "intensity": "moderate"},
        {"day": 2, "focus": "aerobic_easy", "intensity": "low"},
        {"day": 3, "focus": "strength_upper", "intensity": "moderate"},
        {"day": 4, "focus": "quality_endurance", "intensity": "high"},
        {"day": 5, "focus": "mobility_or_easy_aerobic", "intensity": "low"},
        {"day": 6, "focus": "full_body_or_skill", "intensity": "moderate"},
    ]
    return templates[:days]


def performance_metrics(sessions: Iterable[dict]) -> dict:
    """Summarize completed sessions; do not use ACWR as an injury prediction."""
    rows = list(sessions)
    if not rows:
        return {"sessions": 0, "weekly_load": 0, "trend": "insufficient_data", "records": []}
    loads = []
    for row in rows:
        minutes = max(0, float(row.get("duration_minutes") or 0))
        session_rpe = float(row.get("session_rpe") or 0)
        loads.append(minutes * session_rpe)
    recent = loads[-7:]
    previous = loads[-14:-7]
    trend = "insufficient_data"
    if len(previous) >= 3 and len(recent) >= 3:
        delta = mean(recent) - mean(previous)
        trend = "increasing" if delta > 10 else "decreasing" if delta < -10 else "stable"
    best = {}
    for row in rows:
        for key in ("distance_meters", "average_power_w", "average_pace_seconds_per_km", "weight_kg", "reps"):
            value = row.get(key)
            if value is not None:
                best[key] = max(best.get(key, value), value) if key not in {"duration_seconds", "average_pace_seconds_per_km"} else min(best.get(key, value), value)
    return {"sessions": len(rows), "weekly_load": round(sum(recent), 1), "trend": trend, "records": [{"metric": k, "best": v} for k, v in best.items()], "notice": "Session load = duration × session RPE; use as a descriptive trend, not a validated injury-risk score."}


def life_stage_guidance(stage: str, discipline: str = "general") -> dict:
    """Safety-first education. No pregnancy clearance, diagnosis or return-to-sport."""
    key = stage.lower().replace("-", "_").replace(" ", "_")
    common = "Individualize around symptoms, training history, medical/obstetric history and goals; obtain qualified clinical guidance when indicated."
    if key in {"pregnancy", "embarazo"}:
        return {"stage": "pregnancy", "programming": ["For uncomplicated pregnancy, physical activity can generally continue with individualized modifications.", "Avoid contact/collision and fall-risk activities when the risk is material; modify position, intensity and loading as pregnancy progresses.", "Stop and seek clinical advice for warning symptoms; do not use this app as obstetric clearance."], "guardrail": "Require user confirmation of clinician guidance and display a prominent referral notice. KenFit must not prescribe a pregnancy-specific progression without a qualified clinical protocol.", "notice": common}
    if key in {"postpartum", "posparto", "post_partum"}:
        return {"stage": "postpartum", "programming": ["Return is gradual and symptom-led; consider delivery mode, complications, pelvic-floor symptoms, pain, sleep and prior training.", "Progress walking and low-impact aerobic work before adding demanding strength, impact or sport-specific intensity when appropriate.", "Pelvic heaviness, urinary/fecal leakage, wound pain, bleeding concerns or abdominal/pelvic pain warrant assessment by a qualified clinician."], "guardrail": "No automatic return-to-running date or clearance. Require clinician/physiotherapist review for symptoms or high-impact return.", "notice": common}
    if key in {"menopause", "menopausia", "perimenopause", "perimenopausia"}:
        return {"stage": "menopause", "programming": ["Prioritize progressive resistance training for strength and muscle function, alongside weight-bearing activity as tolerated.", "Include balance, power scaled to ability, and aerobic conditioning; adjust session timing, cooling and recovery for symptoms.", "Do not assume hormone status from age or symptoms, and do not present exercise as a substitute for osteoporosis assessment or treatment."], "guardrail": "Adapt to fracture history, osteoporosis, joint symptoms, cardiovascular risk and clinician advice.", "notice": common}
    raise ValueError("stage must be pregnancy, postpartum or menopause")


def build_discipline_blueprint(discipline: str, level: str = "beginner", weeks: int = 4) -> dict:
    """Return structured domain prescriptions for supported sport disciplines."""
    key = discipline.lower()
    if key not in SUPPORTED_DISCIPLINES:
        raise ValueError(f"Unsupported discipline: {discipline}")
    if key == "cycling":
        sessions = [cycling_session("endurance", level, 40), cycling_session("tempo", level, 35), cycling_session("threshold", level, 40)]
    elif key == "calisthenics":
        sessions = [{"discipline": key, "exercises": calisthenics_session(level)}]
    elif key == "weightlifting":
        sessions = [{"discipline": key, "exercises": weightlifting_session(level)}]
    elif key == "power":
        sessions = [{"discipline": key, "exercises": power_session(level)}]
    elif key == "conditioning":
        sessions = [conditioning_session(level)]
    elif key == "hybrid":
        sessions = [{"discipline": key, "week": hybrid_week(4)}]
    else:
        sessions = []
    phases = periodize(weeks)
    weekly_schedule = []
    for phase in phases:
        adjusted_sessions = []
        for session in sessions:
            adjusted = dict(session)
            if "exercises" in adjusted:
                adjusted["exercises"] = [
                    {
                        **item,
                        "sets": max(1, round(item.get("sets", 1) * phase.set_multiplier)),
                    }
                    if "sets" in item else dict(item)
                    for item in adjusted["exercises"]
                ]
            if "rounds" in adjusted:
                adjusted["rounds"] = max(1, round(adjusted["rounds"] * phase.set_multiplier))
            if "main" in adjusted:
                adjusted["main"] = [
                    {
                        **block,
                        **({
                            "repeats": max(1, round(block["repeats"] * phase.set_multiplier))
                        } if "repeats" in block else {}),
                        **({
                            "minutes": max(1, round(block["minutes"] * phase.set_multiplier))
                        } if "minutes" in block else {}),
                    }
                    for block in adjusted["main"]
                ]
            adjusted_sessions.append(adjusted)
        weekly_schedule.append({
            "week": phase.week,
            "phase": phase.phase,
            "effort_rpe": phase.effort_rpe,
            "progression_note": phase.progression_note,
            "sessions": adjusted_sessions,
        })
    return {
        "discipline": key,
        "weeks": [w.__dict__ for w in phases],
        "weekly_schedule": weekly_schedule,
        "sessions": sessions,
        "catalogue_codes": DISCIPLINE_EXERCISES.get(key, []),
    }



def exercise_code_from_name(name: str) -> str | None:
    """Map common seeded/user exercise labels to stable taxonomy codes."""
    key = "".join(ch.lower() for ch in name if ch.isalnum())
    aliases = {
        "bodyweightsquat": "bodyweight_squat",
        "inclinepushup": "incline_push_up",
        "pushup": "push_up",
        "glutebridge": "glute_bridge",
        "birddog": "bird_dog",
        "easyrun": "easy_run",
        "hipmobility": "mobility_flow",
        "shouldermobility": "mobility_flow",
        "gobletsquat": "goblet_squat",
        "romaniandeadlift": "romanian_deadlift",
        "onearmrow": "one_arm_row",
        "easyride": "easy_ride",
        "temporide": "tempo_ride",
        "thresholdintervals": "threshold_intervals",
        "vo2intervals": "vo2_intervals",
        "bikesprint": "bike_sprint",
        "pullup": "pull_up",
        "invertedrow": "inverted_row",
        "plank": "plank",
        "frontsquat": "front_squat",
        "hangpowerclean": "hang_power_clean",
        "cleanpull": "clean_pull",
        "snatchpull": "snatch_pull",
        "boxjump": "box_jump",
        "broadjump": "broad_jump",
        "kettlebellswing": "kettlebell_swing",
        "burpee": "burpee",
        "rowerinterval": "rower_interval",
        "farmercarry": "farmer_carry",
        "barbellbacksquat": "barbell_back_squat",
        "barbellbenchpress": "barbell_bench_press",
        "conventionaldeadlift": "conventional_deadlift",
        "dumbbellinclinepress": "dumbbell_incline_press",
        "dumbbelllateralraise": "dumbbell_lateral_raise",
        "resistancebandrow": "resistance_band_row",
        "pronewraise": "prone_w_raise",
        "ringrow": "ring_row",
        "parallelbardip": "parallel_bar_dip",
        "hangingkneeraise": "hanging_knee_raise",
        "temporun": "tempo_run",
        "runintervals": "run_intervals",
        "longeasyrun": "long_easy_run",
        "thoracicrotation": "thoracic_rotation",
        "anklemobility": "ankle_mobility",
        "hipflexormobility": "hip_flexor_mobility",
        "endurancelonginterval": "endurance_long_interval",
        "hybridmobilityflow": "hybrid_mobility_flow",
        "hybridconditioningintervals": "hybrid_conditioning_intervals",
    }
    return aliases.get(key)
