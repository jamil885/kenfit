"""Idempotently seed gym machine and cable exercises after schema migrations.

Run with: python -m app.seed_gym_catalog
This command does not insert demo foods or sample training plans.
"""

from sqlalchemy import select

from app.core.database import SessionLocal
from app.engine.advanced_training import EXERCISE_CATALOG
from app.models import Exercise, ExerciseMuscle, MuscleGroup
from app.services.discipline import ensure_discipline


def seed_gym_catalog(db):
    """Add or reconcile built-in machine and cable exercises in the given session."""
    ensure_discipline(db, "strength")

    muscle_names = {
        muscle
        for item in EXERCISE_CATALOG
        if item["equipment"] in {"machine", "cable"}
        for muscle in item["primary"] + item["secondary"]
    }
    for name in muscle_names:
        if db.scalar(select(MuscleGroup).where(MuscleGroup.name == name)) is None:
            db.add(MuscleGroup(name=name))
    db.flush()

    muscle_ids = {
        muscle.name: muscle.id for muscle in db.scalars(select(MuscleGroup))
    }
    for item in EXERCISE_CATALOG:
        if item["equipment"] not in {"machine", "cable"}:
            continue

        exercise = db.scalar(
            select(Exercise).where(
                Exercise.name == item["name"],
                Exercise.source == "SYSTEM",
            )
        )
        if exercise is None:
            exercise = Exercise(
                name=item["name"],
                discipline=item["discipline"],
                modality=item["modality"],
                exercise_type=item["exercise_type"],
                equipment=item["equipment"],
                difficulty=item["difficulty"],
                instructions=item["instructions"],
                owner_id=None,
                source="SYSTEM",
                visibility="platform",
            )
            db.add(exercise)
            db.flush()
        else:
            exercise.discipline = item["discipline"]
            exercise.modality = item["modality"]
            exercise.exercise_type = item["exercise_type"]
            exercise.equipment = item["equipment"]
            exercise.difficulty = item["difficulty"]
            exercise.instructions = item["instructions"]

        existing = {
            (link.muscle_group_id, link.role)
            for link in db.scalars(
                select(ExerciseMuscle).where(
                    ExerciseMuscle.exercise_id == exercise.id
                )
            )
        }
        for role, names in (
            ("primary", item["primary"]),
            ("secondary", item["secondary"]),
        ):
            for muscle_name in names:
                muscle_id = muscle_ids.get(muscle_name)
                if muscle_id is not None and (muscle_id, role) not in existing:
                    db.add(
                        ExerciseMuscle(
                            exercise_id=exercise.id,
                            muscle_group_id=muscle_id,
                            role=role,
                        )
                    )
    db.flush()


def main():
    with SessionLocal() as db:
        seed_gym_catalog(db)
        db.commit()


if __name__ == "__main__":
    main()
