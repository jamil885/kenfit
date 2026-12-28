"""Seed core gym-machine exercises for gym-only strength plans.

Revision ID: a8d3e6f901bc
Revises: f7c2a9d4e611
Create Date: 2026-12-28
"""
import sqlalchemy as sa

from alembic import op

revision = "a8d3e6f901bc"
down_revision = "f7c2a9d4e611"
branch_labels = None
depends_on = None

EXERCISES = (
    ("Leg press", "squat", "Keep the pelvis supported, lower only as far as control allows, and do not lock the knees forcefully.", ("quadriceps", "glutes"), ("hamstrings",)),
    ("Chest press machine", "horizontal_push", "Set the handles around mid-chest, keep shoulders supported, and press without snapping the elbows.", ("chest",), ("triceps", "shoulders")),
    ("Seated leg curl", "knee_flexion", "Align the machine pivot with the knee and curl smoothly without lifting the hips.", ("hamstrings",), ("calves",)),
    ("Leg extension", "knee_extension", "Align the knee with the machine pivot and extend through a comfortable range without swinging.", ("quadriceps",), ()),
    ("Pec deck", "horizontal_adduction", "Keep a soft bend in the elbows and bring the arms together without forcing shoulder range.", ("chest",), ("shoulders",)),
)


def upgrade():
    bind = op.get_bind()
    muscle_names = {muscle for item in EXERCISES for muscle in item[3] + item[4]}
    for muscle_name in muscle_names:
        bind.execute(
            sa.text(
                "INSERT INTO muscle_groups (name) SELECT :name "
                "WHERE NOT EXISTS (SELECT 1 FROM muscle_groups WHERE name = :name)"
            ),
            {"name": muscle_name},
        )
    for name, modality, instructions, primary, secondary in EXERCISES:
        bind.execute(
            sa.text(
                """
                INSERT INTO exercises
                    (name, description, discipline, modality, exercise_type, equipment,
                     difficulty, instructions, is_active, created_at, owner_id, source,
                     visibility, parent_id)
                SELECT :name, NULL, 'strength', :modality, 'resistance', 'machine',
                       'beginner', :instructions, TRUE, CURRENT_TIMESTAMP, NULL, 'SYSTEM',
                       'platform', NULL
                WHERE NOT EXISTS (
                    SELECT 1 FROM exercises WHERE name = :name AND source = 'SYSTEM'
                )
                """
            ),
            {"name": name, "modality": modality, "instructions": instructions},
        )
        exercise_id = bind.execute(
            sa.text("SELECT id FROM exercises WHERE name = :name AND source = 'SYSTEM'"),
            {"name": name},
        ).scalar_one()
        for role, muscles in (("primary", primary), ("secondary", secondary)):
            for muscle_name in muscles:
                bind.execute(
                    sa.text(
                        """
                        INSERT INTO exercise_muscles (exercise_id, muscle_group_id, role)
                        SELECT :exercise_id, id, :role FROM muscle_groups WHERE name = :muscle
                        AND NOT EXISTS (
                            SELECT 1 FROM exercise_muscles
                            WHERE exercise_id = :exercise_id AND muscle_group_id = muscle_groups.id
                              AND role = :role
                        )
                        """
                    ),
                    {"exercise_id": exercise_id, "muscle": muscle_name, "role": role},
                )


def downgrade():
    # Keep seeded exercises and links: users may already have referenced them
    # from workouts after this migration. Removing them would orphan content.
    pass
