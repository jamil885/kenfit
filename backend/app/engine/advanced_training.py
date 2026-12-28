"""Advanced, evidence-informed multi-discipline training primitives.

The catalogue is a seed source, not a claim that one template suits every athlete.
All intensity prescriptions are RPE/talk-test based unless an athlete has supplied
valid individual threshold data. Clinical life-stage guidance is educational only.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from sqlalchemy import select

from app.models.exercise import Exercise
from app.models.exercise_muscle import ExerciseMuscle
from app.models.muscle_group import MuscleGroup
from app.models.training import PlanDay, Workout

# name, discipline, equipment, difficulty, movement pattern/modality, exercise type,
# instructions, primary muscles, secondary muscles
EXERCISE_CATALOG: tuple[dict[str, Any], ...] = (
    # Strength / hypertrophy: movement-pattern coverage, not only anterior-chain work.
    {"name":"Goblet squat","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Keep the trunk braced and use a controlled, comfortable squat depth.","primary":["quadriceps","glutes"],"secondary":["core"]},
    {"name":"Romanian deadlift","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"hinge","exercise_type":"resistance","instructions":"Hinge at the hips with a neutral spine and controlled range.","primary":["hamstrings","glutes"],"secondary":["back","core"]},
    {"name":"Dumbbell bench press","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"horizontal_push","exercise_type":"resistance","instructions":"Lower under control and press without losing shoulder position.","primary":["chest"],"secondary":["triceps","shoulders"]},
    {"name":"One-arm dumbbell row","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"resistance","instructions":"Pull toward the hip without rotating the trunk.","primary":["back"],"secondary":["biceps","core"]},
    {"name":"Overhead press","discipline":"strength","equipment":"dumbbell","difficulty":"intermediate","modality":"vertical_push","exercise_type":"resistance","instructions":"Brace and press overhead without excessive lumbar extension.","primary":["shoulders"],"secondary":["triceps","core"]},
    {"name":"Lat pulldown","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"vertical_pull","exercise_type":"resistance","instructions":"Pull elbows down while keeping the rib cage controlled.","primary":["back"],"secondary":["biceps"]},
    {"name":"Split squat","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"unilateral_squat","exercise_type":"resistance","instructions":"Use a stable stance and controlled knee and hip tracking.","primary":["quadriceps","glutes"],"secondary":["hamstrings","core"]},
    {"name":"Standing calf raise","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"ankle_plantarflexion","exercise_type":"resistance","instructions":"Use full comfortable range with a controlled lowering phase.","primary":["calves"],"secondary":[]},
    {"name":"Incline push-up","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"horizontal_push","exercise_type":"resistance","instructions":"Keep a straight trunk and choose an incline that preserves control.","primary":["chest"],"secondary":["triceps","shoulders","core"]},
    {"name":"Glute bridge","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"hip_extension","exercise_type":"resistance","instructions":"Extend hips without arching the lower back.","primary":["glutes"],"secondary":["hamstrings","core"]},
    {"name":"Bird dog","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"anti_rotation","exercise_type":"stability","instructions":"Reach opposite arm and leg while keeping the pelvis level.","primary":["core"],"secondary":["back","glutes"]},
    {"name":"Bodyweight squat","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Use controlled depth and stable foot pressure.","primary":["quadriceps","glutes"],"secondary":["core"]},
    {"name":"Seated cable row","discipline":"strength","equipment":"cable","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"resistance","instructions":"Pull smoothly and avoid momentum or shrugging.","primary":["back"],"secondary":["biceps","shoulders"]},

    {"name":"Leg press","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Keep the pelvis supported, lower only as far as control allows, and do not lock the knees forcefully.","primary":["quadriceps","glutes"],"secondary":["hamstrings"]},
    {"name":"Chest press machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"horizontal_push","exercise_type":"resistance","instructions":"Set the handles around mid-chest, keep shoulders supported, and press without snapping the elbows.","primary":["chest"],"secondary":["triceps","shoulders"]},
    {"name":"Seated leg curl","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"knee_flexion","exercise_type":"resistance","instructions":"Align the machine pivot with the knee and curl smoothly without lifting the hips.","primary":["hamstrings"],"secondary":["calves"]},
    {"name":"Leg extension","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"knee_extension","exercise_type":"resistance","instructions":"Align the knee with the machine pivot and extend through a comfortable range without swinging.","primary":["quadriceps"],"secondary":[]},
    {"name":"Pec deck","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"horizontal_adduction","exercise_type":"resistance","instructions":"Keep a soft bend in the elbows and bring the arms together without forcing shoulder range.","primary":["chest"],"secondary":["shoulders"]},

    {"name":"Shoulder press machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"vertical_push","exercise_type":"resistance","instructions":"Set the seat so the handles begin near shoulder height and press without shrugging.","primary":["shoulders"],"secondary":["triceps"]},
    {"name":"Seated row machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"resistance","instructions":"Keep the chest supported where applicable and pull the elbows back without jerking.","primary":["back"],"secondary":["biceps","shoulders"]},
    {"name":"Assisted pull-up machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"vertical_pull","exercise_type":"resistance","instructions":"Choose assistance that allows a controlled full range without swinging.","primary":["back"],"secondary":["biceps","core"]},
    {"name":"Cable triceps pushdown","discipline":"strength","equipment":"cable","difficulty":"beginner","modality":"elbow_extension","exercise_type":"resistance","instructions":"Keep elbows near the torso and extend smoothly without leaning bodyweight onto the cable.","primary":["triceps"],"secondary":["shoulders"]},
    {"name":"Cable biceps curl","discipline":"strength","equipment":"cable","difficulty":"beginner","modality":"elbow_flexion","exercise_type":"resistance","instructions":"Keep upper arms steady and curl without swinging the torso.","primary":["biceps"],"secondary":["forearms"]},
    {"name":"Cable face pull","discipline":"strength","equipment":"cable","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"resistance","instructions":"Pull the rope toward face height with elbows high and controlled shoulder movement.","primary":["shoulders"],"secondary":["back"]},
    {"name":"Hip abduction machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"hip_abduction","exercise_type":"resistance","instructions":"Keep the pelvis stable and move the knees outward without bouncing.","primary":["glutes"],"secondary":[]},
    {"name":"Hip adduction machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"hip_adduction","exercise_type":"resistance","instructions":"Bring the pads together smoothly and return slowly without forcing the range.","primary":["adductors"],"secondary":[]},
    {"name":"Calf raise machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"ankle_plantarflexion","exercise_type":"resistance","instructions":"Use a controlled full range and pause briefly at the top without bouncing.","primary":["calves"],"secondary":[]},
    {"name":"Back extension machine","discipline":"strength","equipment":"machine","difficulty":"beginner","modality":"trunk_extension","exercise_type":"resistance","instructions":"Move through a comfortable range while keeping the motion controlled; avoid hyperextending the lower back.","primary":["back"],"secondary":["glutes","hamstrings"]},
    # Cycling: segments are separately prescribed time blocks; no invented FTP zones.
    {"name":"Cycling aerobic warm-up","discipline":"cycling","equipment":"bike","difficulty":"beginner","modality":"warm_up","exercise_type":"aerobic","instructions":"Ride easily; increase cadence gradually while maintaining conversational effort.","primary":["quadriceps"],"secondary":["glutes","hamstrings","calves"]},
    {"name":"Cycling endurance interval","discipline":"cycling","equipment":"bike","difficulty":"beginner","modality":"aerobic_base","exercise_type":"endurance","instructions":"Maintain a steady talk-test pace. Use RPE 3-4 if no personal zones are available.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Cycling tempo interval","discipline":"cycling","equipment":"bike","difficulty":"intermediate","modality":"tempo","exercise_type":"interval","instructions":"Sustain controlled, comfortably hard effort (about RPE 6); do not infer FTP from body weight.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Cycling high-intensity interval","discipline":"cycling","equipment":"bike","difficulty":"advanced","modality":"vo2_interval","exercise_type":"interval","instructions":"Hard but repeatable effort (RPE 8); end the interval if power or technique collapses.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Cycling recovery spin","discipline":"cycling","equipment":"bike","difficulty":"beginner","modality":"recovery","exercise_type":"recovery","instructions":"Very easy spin (RPE 1-2), focused on relaxed pedalling.","primary":["quadriceps"],"secondary":["glutes","calves"]},
    {"name":"Cycling cool-down","discipline":"cycling","equipment":"bike","difficulty":"beginner","modality":"cool_down","exercise_type":"aerobic","instructions":"Reduce resistance and cadence gradually; finish easy.","primary":["quadriceps"],"secondary":["glutes","hamstrings"]},
    # Calisthenics: progress by leverage, range, assistance and control.
    {"name":"Assisted pull-up","discipline":"calisthenics","equipment":"pullup_bar","difficulty":"beginner","modality":"vertical_pull","exercise_type":"skill_strength","instructions":"Use assistance that allows a controlled full range without swinging.","primary":["back"],"secondary":["biceps","core"]},
    {"name":"Inverted row","discipline":"calisthenics","equipment":"bar","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"skill_strength","instructions":"Keep the body aligned and adjust bar height to scale difficulty.","primary":["back"],"secondary":["biceps","shoulders","core"]},
    {"name":"Push-up","discipline":"calisthenics","equipment":"bodyweight","difficulty":"beginner","modality":"horizontal_push","exercise_type":"skill_strength","instructions":"Scale with incline or knee support; maintain trunk alignment.","primary":["chest"],"secondary":["triceps","shoulders","core"]},
    {"name":"Pike push-up","discipline":"calisthenics","equipment":"bodyweight","difficulty":"intermediate","modality":"vertical_push","exercise_type":"skill_strength","instructions":"Use a pain-free range and progress shoulder loading gradually.","primary":["shoulders"],"secondary":["triceps","core"]},
    {"name":"Hollow body hold","discipline":"calisthenics","equipment":"bodyweight","difficulty":"beginner","modality":"anti_extension","exercise_type":"isometric","instructions":"Keep the lower back controlled; bend knees to scale the lever.","primary":["core"],"secondary":[]},
    {"name":"Calisthenics bodyweight squat","discipline":"calisthenics","equipment":"bodyweight","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Use controlled depth and stable foot pressure.","primary":["quadriceps","glutes"],"secondary":["core"]},
    {"name":"Bulgarian split squat","discipline":"calisthenics","equipment":"bodyweight","difficulty":"intermediate","modality":"unilateral_squat","exercise_type":"resistance","instructions":"Use support if needed and keep repetitions smooth.","primary":["quadriceps","glutes"],"secondary":["hamstrings","core"]},
    # Weightlifting: technical drills first; no maximal testing or automatic %1RM.
    {"name":"Snatch technique from hang","discipline":"weightlifting","equipment":"barbell","difficulty":"intermediate","modality":"snatch","exercise_type":"olympic_technique","instructions":"Use a light technique load; prioritize bar path, balance and receiving position.","primary":["glutes","quadriceps"],"secondary":["shoulders","back","core"]},
    {"name":"Clean technique from hang","discipline":"weightlifting","equipment":"barbell","difficulty":"intermediate","modality":"clean","exercise_type":"olympic_technique","instructions":"Keep the load submaximal and receive with stable posture; stop on technical errors.","primary":["glutes","quadriceps"],"secondary":["back","shoulders","core"]},
    {"name":"Jerk footwork drill","discipline":"weightlifting","equipment":"barbell","difficulty":"beginner","modality":"jerk","exercise_type":"technical_drill","instructions":"Practice footwork and a stable receiving position with a dowel or light bar.","primary":["quadriceps"],"secondary":["glutes","core","shoulders"]},
    {"name":"Clean pull","discipline":"weightlifting","equipment":"barbell","difficulty":"intermediate","modality":"pull","exercise_type":"power_resistance","instructions":"Accelerate through extension while maintaining close bar path and balance.","primary":["glutes","quadriceps"],"secondary":["hamstrings","back","calves"]},
    {"name":"Front squat","discipline":"weightlifting","equipment":"barbell","difficulty":"intermediate","modality":"squat","exercise_type":"resistance","instructions":"Maintain a secure rack position and controlled depth.","primary":["quadriceps"],"secondary":["glutes","core","back"]},
    # Power: low contacts/reps, full recovery and intent.
    {"name":"Countermovement jump","discipline":"power","equipment":"bodyweight","difficulty":"beginner","modality":"vertical_jump","exercise_type":"plyometric","instructions":"Jump with maximal intent; stop when jump height or landing quality declines.","primary":["quadriceps","glutes"],"secondary":["calves","core"]},
    {"name":"Medicine ball chest pass","discipline":"power","equipment":"medicine_ball","difficulty":"beginner","modality":"horizontal_power","exercise_type":"ballistic","instructions":"Use a light ball and maximal intent; reset fully between repetitions.","primary":["chest"],"secondary":["triceps","shoulders","core"]},
    {"name":"Broad jump","discipline":"power","equipment":"bodyweight","difficulty":"intermediate","modality":"horizontal_jump","exercise_type":"plyometric","instructions":"Land quietly with control; use low repetitions and full recovery.","primary":["glutes","quadriceps"],"secondary":["hamstrings","calves","core"]},
    {"name":"Kettlebell swing","discipline":"power","equipment":"kettlebell","difficulty":"intermediate","modality":"hip_hinge_power","exercise_type":"ballistic","instructions":"Drive from the hips; do not turn the swing into a squat or lumbar extension.","primary":["glutes","hamstrings"],"secondary":["core","back"]},
    # Conditioning: scalable work/recovery blocks; no all-out default.
    {"name":"Row ergometer interval","discipline":"conditioning","equipment":"rower","difficulty":"beginner","modality":"mixed_aerobic","exercise_type":"interval","instructions":"Use repeatable RPE 6-7 efforts and preserve stroke mechanics.","primary":["back","quadriceps"],"secondary":["glutes","hamstrings","core"]},
    {"name":"Air bike interval","discipline":"conditioning","equipment":"air_bike","difficulty":"beginner","modality":"mixed_aerobic","exercise_type":"interval","instructions":"Keep effort repeatable; scale duration before intensity.","primary":["quadriceps"],"secondary":["glutes","shoulders","core"]},
    {"name":"Farmer carry","discipline":"conditioning","equipment":"dumbbell","difficulty":"beginner","modality":"loaded_carry","exercise_type":"loaded_conditioning","instructions":"Walk tall with stable steps and a load that does not compromise posture.","primary":["core"],"secondary":["forearms","shoulders","glutes"]},
    {"name":"Step-up","discipline":"conditioning","equipment":"box","difficulty":"beginner","modality":"unilateral_step","exercise_type":"resistance_conditioning","instructions":"Use a stable box height and controlled lowering.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves","core"]},
    # Hybrid combines resistance and aerobic pieces in one plan, not one blended metric.
    {"name":"Hybrid strength circuit squat","discipline":"hybrid","equipment":"dumbbell","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Perform controlled strength repetitions before the aerobic block.","primary":["quadriceps","glutes"],"secondary":["core"]},
    {"name":"Hybrid strength circuit row","discipline":"hybrid","equipment":"dumbbell","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"resistance","instructions":"Keep each repetition controlled; do not race the strength movement.","primary":["back"],"secondary":["biceps","core"]},
    {"name":"Hybrid aerobic bike","discipline":"hybrid","equipment":"bike","difficulty":"beginner","modality":"aerobic_base","exercise_type":"endurance","instructions":"Use conversational intensity and track aerobic load separately from strength work.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Hybrid run-walk","discipline":"hybrid","equipment":"none","difficulty":"beginner","modality":"aerobic_base","exercise_type":"endurance","instructions":"Alternate easy running and walking; keep the effort conversational.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Shuttle run intervals","discipline":"conditioning","equipment":"none","difficulty":"beginner","modality":"shuttle_run","exercise_type":"interval","instructions":"Use short controlled shuttles with full walking recovery; avoid maximal sprinting as a default.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves","core"]},
    {"name":"Mountain climber intervals","discipline":"conditioning","equipment":"bodyweight","difficulty":"beginner","modality":"anti_extension","exercise_type":"interval","instructions":"Move at a repeatable pace while keeping the trunk stable; slow down before losing alignment.","primary":["core"],"secondary":["shoulders","quadriceps"]},
    {"name":"Burpee step-back intervals","discipline":"conditioning","equipment":"bodyweight","difficulty":"beginner","modality":"full_body","exercise_type":"interval","instructions":"Step back rather than jump to scale impact; maintain smooth breathing and controlled transitions.","primary":["quadriceps","chest"],"secondary":["shoulders","triceps","core"]},
    {"name":"Hybrid bodyweight squat","discipline":"hybrid","equipment":"bodyweight","difficulty":"beginner","modality":"squat","exercise_type":"resistance","instructions":"Perform controlled squats before the easy aerobic block.","primary":["quadriceps","glutes"],"secondary":["core"]},
    {"name":"Hybrid incline push-up","discipline":"hybrid","equipment":"bodyweight","difficulty":"beginner","modality":"horizontal_push","exercise_type":"resistance","instructions":"Use a stable incline and leave repetitions in reserve.","primary":["chest"],"secondary":["triceps","shoulders","core"]},
    {"name":"Endurance aerobic interval","discipline":"endurance","equipment":"none","difficulty":"beginner","modality":"aerobic_base","exercise_type":"endurance","instructions":"Use brisk walking or easy run-walk at a conversational pace; progress duration gradually.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},

    {"name":"Barbell back squat","discipline":"strength","equipment":"barbell","difficulty":"intermediate","modality":"squat","exercise_type":"movement","instructions":"Brace the trunk, keep the bar balanced over mid-foot and squat through a controlled range.","primary":["quadriceps","glutes"],"secondary":["hamstrings","core"]},
    {"name":"Barbell bench press","discipline":"strength","equipment":"barbell","difficulty":"intermediate","modality":"horizontal_push","exercise_type":"movement","instructions":"Keep the shoulder blades stable, lower the bar under control and press without bouncing.","primary":["chest"],"secondary":["shoulders","triceps"]},
    {"name":"Conventional deadlift","discipline":"strength","equipment":"barbell","difficulty":"intermediate","modality":"hinge","exercise_type":"movement","instructions":"Brace before lifting, keep the bar close and stand by extending hips and knees together.","primary":["hamstrings","glutes"],"secondary":["back","core"]},
    {"name":"Dumbbell incline press","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"horizontal_push","exercise_type":"movement","instructions":"Set a moderate bench incline, lower the dumbbells with control and keep wrists stacked.","primary":["chest"],"secondary":["shoulders","triceps"]},
    {"name":"Dumbbell lateral raise","discipline":"strength","equipment":"dumbbell","difficulty":"beginner","modality":"shoulder_abduction","exercise_type":"movement","instructions":"Raise the dumbbells to a comfortable shoulder-height range without swinging or shrugging.","primary":["shoulders"],"secondary":["back"]},
    {"name":"Resistance band row","discipline":"strength","equipment":"resistance_band","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"movement","instructions":"Anchor the band securely, pull elbows back and keep the torso still.","primary":["back"],"secondary":["biceps","shoulders"]},
    {"name":"Prone W raise","discipline":"strength","equipment":"bodyweight","difficulty":"beginner","modality":"horizontal_pull","exercise_type":"movement","instructions":"Lie face down, form a W with the arms and lift gently while keeping the neck relaxed.","primary":["back"],"secondary":["shoulders"]},
    {"name":"Ring row","discipline":"calisthenics","equipment":"pullup_bar","difficulty":"intermediate","modality":"horizontal_pull","exercise_type":"movement","instructions":"Keep the body aligned, pull the chest toward the handles and adjust body angle to scale difficulty.","primary":["back"],"secondary":["biceps","core"]},
    {"name":"Parallel bar dip","discipline":"calisthenics","equipment":"pullup_bar","difficulty":"intermediate","modality":"vertical_push","exercise_type":"movement","instructions":"Use assistance if needed, keep shoulders comfortable and lower only through a controlled range.","primary":["triceps","chest"],"secondary":["shoulders"]},
    {"name":"Hanging knee raise","discipline":"calisthenics","equipment":"pullup_bar","difficulty":"intermediate","modality":"trunk_flexion","exercise_type":"movement","instructions":"Hang with control, raise knees without swinging and lower slowly.","primary":["core"],"secondary":["glutes"]},
    {"name":"Tempo run","discipline":"running","equipment":"none","difficulty":"intermediate","modality":"tempo_run","exercise_type":"endurance","instructions":"Run at a comfortably hard, controlled effort; you should be able to speak only in short phrases.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Run intervals","discipline":"running","equipment":"none","difficulty":"intermediate","modality":"run_intervals","exercise_type":"endurance","instructions":"Repeat controlled faster segments with easy recovery; stop the fast work if form deteriorates.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Long easy run","discipline":"running","equipment":"none","difficulty":"beginner","modality":"long_run","exercise_type":"endurance","instructions":"Keep the pace conversational and progress total time gradually; use walk breaks when needed.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},
    {"name":"Thoracic rotation","discipline":"mobility","equipment":"none","difficulty":"beginner","modality":"thoracic_rotation","exercise_type":"mobility","instructions":"Rotate gently through the upper back while keeping the pelvis stable and the range pain-free.","primary":["back"],"secondary":["core"]},
    {"name":"Ankle mobility","discipline":"mobility","equipment":"none","difficulty":"beginner","modality":"ankle_mobility","exercise_type":"mobility","instructions":"Move the knee forward over the foot while keeping the heel grounded and avoiding pain.","primary":["calves"],"secondary":["quadriceps"]},
    {"name":"Hip flexor mobility","discipline":"mobility","equipment":"none","difficulty":"beginner","modality":"hip_mobility","exercise_type":"mobility","instructions":"Use a stable half-kneeling position, gently shift forward and avoid arching the lower back.","primary":["glutes"],"secondary":["core"]},
    {"name":"Endurance long interval","discipline":"endurance","equipment":"none","difficulty":"beginner","modality":"aerobic_base","exercise_type":"endurance","instructions":"Choose brisk walking or easy run-walk at a conversational pace; build duration gradually.","primary":["quadriceps","glutes"],"secondary":["hamstrings","calves"]},,

    {"name":"Hybrid mobility flow","discipline":"hybrid","equipment":"none","difficulty":"beginner","modality":"mobility_flow","exercise_type":"mobility","instructions":"Move through a short, controlled sequence for hips, ankles and shoulders; stay within a comfortable range.","primary":[],"secondary":[]},
    {"name":"Hybrid conditioning intervals","discipline":"hybrid","equipment":"bodyweight","difficulty":"beginner","modality":"conditioning","exercise_type":"interval","instructions":"Complete repeatable 30-second efforts with easy recovery; reduce pace before technique breaks down.","primary":["quadriceps","chest"],"secondary":["shoulders","core"]},
)


def periodization_week(week: int, total_weeks: int, discipline: str, goal: str) -> dict[str, Any]:
    """Return an explainable weekly wave; never infer a maximal strength value."""
    if week < 1 or total_weeks < 1 or week > total_weeks:
        raise ValueError("week must be within the plan")
    if total_weeks == 1:
        phase, factor, target = "introductory", 0.8, "RPE 5-6; technique and tolerance"
    elif week == total_weeks:
        phase, factor, target = ("taper" if discipline in {"cycling", "running"} else "deload"), 0.65, "RPE 5-6; reduce fatigue"
    elif week % 4 == 0:
        phase, factor, target = "deload", 0.7, "RPE 5-6; reduce volume"
    elif week <= 2:
        phase, factor, target = "base", 0.75 + 0.15 * (week - 1), "RPE 6-7; build repeatable technique"
    else:
        phase, factor, target = "build", min(1.0, 0.9 + 0.05 * ((week - 2) % 3)), "RPE 7-8; progress only with recovery"
    if discipline == "power":
        target = (
            "RPE 5; explosive intent; stop if quality falls"
            if phase in {"deload", "taper"}
            else "RPE 6-7; explosive intent; stop if quality falls"
        )
    if discipline == "weightlifting":
        target = (
            "RPE 5; technical quality, no missed lifts"
            if phase in {"deload", "taper"}
            else "RPE 6-7; technical quality, no missed lifts"
        )
    if discipline in {"cycling", "running", "endurance", "hybrid"}:
        target = "Talk test/RPE; use individually tested zones only"
    return {"week": week, "phase": phase, "volume_factor": round(factor, 2), "intensity_target": target}


def catalogue_for(discipline: str) -> list[dict[str, Any]]:
    key = discipline.strip().lower()
    return [item for item in EXERCISE_CATALOG if item["discipline"] == key]


def calculate_weekly_volume(db, plan_id: int, week: int | None = None) -> dict[str, Any]:
    """Count planned resistance sets by muscle: primary=1, secondary=0.5.

    This is a transparent planning estimate, not a validated physiological measure.
    Aerobic/interval work is excluded from hypertrophy set totals.
    """
    statement = select(PlanDay).where(PlanDay.plan_id == plan_id)
    if week is not None:
        statement = statement.where(PlanDay.week == week)
    days = list(db.scalars(statement.order_by(PlanDay.week, PlanDay.day)))
    totals: dict[int, dict[str, Any]] = defaultdict(lambda: {"sets": 0.0, "sessions": set(), "direct_sets": 0})
    scheduled_weeks = sorted({d.week for d in days})
    for day in days:
        workout = db.get(Workout, day.workout_id)
        if workout is None:
            continue
        for item in workout.exercises:
            if not item.sets:
                continue
            exercise = db.get(Exercise, item.exercise_id)
            if exercise is None or exercise.discipline not in {"strength", "hypertrophy", "calisthenics", "weightlifting", "power", "hybrid"}:
                continue
            links = list(db.scalars(select(ExerciseMuscle).where(ExerciseMuscle.exercise_id == exercise.id)))
            for link in links:
                muscle = db.get(MuscleGroup, link.muscle_group_id)
                if muscle is None:
                    continue
                bucket = totals[muscle.id]
                multiplier = 1.0 if link.role == "primary" else 0.5
                bucket["sets"] += item.sets * multiplier
                bucket["sessions"].add((day.week, day.day))
                if link.role == "primary":
                    bucket["direct_sets"] += item.sets
    result = []
    for muscle_id, values in sorted(totals.items(), key=lambda pair: pair[0]):
        muscle = db.get(MuscleGroup, muscle_id)
        result.append({
            "muscle_group": muscle.name if muscle else str(muscle_id),
            "effective_set_estimate": round(values["sets"], 1),
            "direct_sets": values["direct_sets"],
            "weekly_frequency": len({(w, d) for w, d in values["sessions"]}),
        })
    return {
        "plan_id": plan_id,
        "weeks_included": scheduled_weeks,
        "week_filter": week,
        "muscle_groups": result,
        "method": "primary set=1.0; secondary set=0.5; aerobic work excluded",
        "limitation": "Planning estimate only; does not account for effort, range, technique, individual anatomy or exercise-specific stimulus.",
    }


def life_stage_guidance(stage: str, postpartum_months: int | None = None) -> dict[str, Any]:
    """Non-diagnostic guidance. No stage-specific workout is auto-cleared."""
    key = stage.strip().lower()
    if key == "pregnancy":
        title = "Actividad física durante el embarazo"
        principles = [
            "En embarazos sin contraindicaciones, la actividad física suele ser beneficiosa; la referencia general de salud pública es acumular 150 minutos semanales de actividad moderada, según tolerancia y consejo obstétrico.",
            "No iniciar ni mantener una carga deportiva intensa sin revisar antecedentes, síntomas y posibles complicaciones con el equipo obstétrico.",
            "Priorizar esfuerzo conversacional, hidratación, control térmico y adaptación del equilibrio, impacto, posición y presión abdominal conforme avanza el embarazo.",
            "Suspender y buscar valoración ante sangrado vaginal, pérdida de líquido, dolor torácico, mareo/síncope, disnea antes del esfuerzo, contracciones dolorosas regulares, dolor o hinchazón de pantorrilla o debilidad que afecte el equilibrio.",
        ]
        boundary = "KenFit no autoriza ejercicio en embarazo ni sustituye el cribado obstétrico. Ante contraindicación, síntoma de alarma o incertidumbre, no generar una sesión y derivar al profesional tratante."
    elif key == "postpartum":
        title = "Retorno progresivo al ejercicio posparto"
        principles = [
            "El retorno depende del tipo de parto, recuperación, complicaciones, suelo pélvico, cicatrización, sueño, lactancia y experiencia previa; no existe una fecha única válida para todas.",
            "Comenzar con movilidad y actividad suave cuando el equipo clínico lo permita; aumentar una variable a la vez y observar dolor, sangrado, sensación de presión/pesadez, escapes urinarios y fatiga.",
            "La progresión hacia fuerza, carrera, saltos y alta intensidad debe basarse en síntomas, función y evaluación individual, no solo en semanas desde el parto.",
            "Dolor persistente, sangrado que aumenta, fiebre, síntomas de trombosis, disnea, dolor torácico, pérdida de control vesical/intestinal o sensación de bulto/pesadez requieren evaluación profesional.",
        ]
        boundary = "No usar un test automático ni el número de semanas posparto como autorización de retorno. Se requiere valoración obstétrica/fisioterapéutica cuando haya síntomas o dudas."
        if postpartum_months is not None:
            principles.append(f"Tiempo posparto informado: {postpartum_months} meses; es contexto, no criterio de autorización.")
    elif key in {"perimenopause", "menopause"}:
        title = "Entrenamiento en perimenopausia y menopausia"
        principles = [
            "Mantener entrenamiento de fuerza progresivo y actividad aeróbica adaptada; incorporar equilibrio y trabajo funcional según capacidad y objetivos.",
            "Ajustar volumen, horarios, pausas y recuperación si síntomas vasomotores, sueño o fatiga afectan la adherencia; no asumir una respuesta uniforme.",
            "La salud ósea depende de múltiples factores; el ejercicio con carga y fuerza puede formar parte de la estrategia, pero no sustituye evaluación de osteoporosis ni tratamiento médico.",
            "La terapia hormonal y los suplementos son decisiones clínicas individualizadas; KenFit no recomienda iniciar, suspender ni modificar tratamientos.",
        ]
        boundary = "Orientación de ejercicio y hábitos, no tratamiento de síntomas menopáusicos, osteoporosis ni indicación hormonal. Consultar al profesional de salud para síntomas o factores de riesgo."
    else:
        raise ValueError("Unsupported life stage")
    return {
        "stage": key,
        "title": title,
        "principles": principles,
        "safety_boundary": boundary,
        "programming_status": "educational_only_no_auto_clearance",
        "professional_review_required_for": ["complications", "red_flag_symptoms", "pain", "pelvic_floor_symptoms", "return_to_high_impact"],
    }


def summarize_performance(logs: list[Any]) -> dict[str, Any]:
    """Summarize user-entered session metrics without estimating missing physiology."""
    completed = sorted(
        (log for log in logs if log.status == "completed"),
        key=lambda log: log.performed_on,
    )

    def mean(field: str, legacy_field: str | None = None):
        values = [
            getattr(log, field, getattr(log, legacy_field, None) if legacy_field else None)
            for log in completed
        ]
        values = [float(value) for value in values if value is not None]
        return round(sum(values) / len(values), 1) if values else None

    weekly_load: dict[str, float] = defaultdict(float)
    recent = []
    total_load = 0.0
    load_sessions = 0
    for log in completed:
        load = None
        if log.session_rpe is not None and log.duration_seconds:
            load = float(log.session_rpe) * (float(log.duration_seconds) / 60)
            iso = log.performed_on.isocalendar()
            weekly_load[f"{iso.year}-W{iso.week:02d}"] += load
            total_load += load
            load_sessions += 1
        recent.append({
            "performed_on": log.performed_on.isoformat(),
            "workout_name": log.workout_name,
            "duration_seconds": log.duration_seconds,
            "session_rpe": log.session_rpe,
            "session_load_au": round(load, 1) if load is not None else None,
            "average_heart_rate_bpm": log.average_heart_rate_bpm,
            "max_heart_rate_bpm": log.max_heart_rate_bpm,
            "average_power_w": log.average_power_w,
            "normalized_power_w": log.normalized_power_w,
            "cadence_rpm": getattr(log, "average_cadence_rpm", getattr(log, "cadence_rpm", None)),
            "elevation_gain_m": log.elevation_gain_m,
        })
    return {
        "sessions": len(completed),
        "duration_seconds": sum(log.duration_seconds or 0 for log in completed),
        "mean_session_rpe": mean("session_rpe"),
        "mean_heart_rate_bpm": mean("average_heart_rate_bpm"),
        "mean_power_w": mean("average_power_w"),
        "mean_cadence_rpm": mean("average_cadence_rpm", "cadence_rpm"),
        "mean_elevation_gain_m": mean("elevation_gain_m"),
        "total_srpe_load_au": round(total_load, 1) if load_sessions else None,
        "weekly_srpe_load": [
            {"week": week, "load_au": round(load, 1)}
            for week, load in sorted(weekly_load.items())
        ],
        "recent_sessions": recent[-20:],
        "notice": (
            "Descriptive summary of self-reported/device-entered values. "
            "Session load is session RPE multiplied by duration in minutes; "
            "it is an internal-load estimate, not a medical or performance diagnosis. "
            "No FTP, VO2max, calorie or medical estimate is inferred."
        ),
    }
