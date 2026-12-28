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

    ("Shoulder press machine", "vertical_push", "Set the seat so the handles begin near shoulder height and press without shrugging.", ("shoulders",), ("triceps",)),
    ("Seated row machine", "horizontal_pull", "Keep the chest supported where applicable and pull the elbows back without jerking.", ("back",), ("biceps", "shoulders")),
    ("Assisted pull-up machine", "vertical_pull", "Choose assistance that allows a controlled full range without swinging.", ("back",), ("biceps", "core")),
    ("Cable triceps pushdown", "elbow_extension", "Keep elbows near the torso and extend smoothly without leaning bodyweight onto the cable.", ("triceps",), ("shoulders",)),
    ("Cable biceps curl", "elbow_flexion", "Keep upper arms steady and curl without swinging the torso.", ("biceps",), ("forearms",)),
    ("Cable face pull", "horizontal_pull", "Pull the rope toward face height with elbows high and controlled shoulder movement.", ("shoulders",), ("back",)),
    ("Hip abduction machine", "hip_abduction", "Keep the pelvis stable and move the knees outward without bouncing.", ("glutes",), ()),
    ("Hip adduction machine", "hip_adduction", "Bring the pads together smoothly and return slowly without forcing the range.", ("adductors",), ()),
    ("Calf raise machine", "ankle_plantarflexion", "Use a controlled full range and pause briefly at the top without bouncing.", ("calves",), ()),
    ("Back extension machine", "trunk_extension", "Move through a comfortable range while keeping the motion controlled; avoid hyperextending the lower back.", ("back",), ("glutes", "hamstrings")),
)


def upgrade():
    bind = op.get_bind()
    bind.execute(
        sa.text(
            "INSERT INTO disciplines (code, name) "
            "SELECT 'strength', 'Strength' "
            "WHERE NOT EXISTS (SELECT 1 FROM disciplines WHERE code = 'strength')"
        )
    )
    muscle_names = {muscle for item in EXERCISES for muscle in item[3] + item[4]}
    for muscle_name in muscle_names:
        bind.execute(
            sa.text(
                "INSERT INTO muscle_groups (name) SELECT CAST(:name AS VARCHAR(100)) "
                "WHERE NOT EXISTS (SELECT 1 FROM muscle_groups "
                "WHERE name = CAST(:name AS VARCHAR(100)))"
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
                SELECT CAST(:name AS VARCHAR(150)), NULL, 'strength', :modality, 'resistance', :equipment,
                       'beginner', :instructions, TRUE, CURRENT_TIMESTAMP, NULL, 'SYSTEM',
                       'platform', NULL
                WHERE NOT EXISTS (
                    SELECT 1 FROM exercises WHERE name = CAST(:name AS VARCHAR(150)) AND source = 'SYSTEM'
                )
                """
            ),
            {"name": name, "modality": modality, "instructions": instructions, "equipment": "cable" if name.startswith("Cable") else "machine"},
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
                        SELECT :exercise_id, id, CAST(:role AS VARCHAR(20))
                        FROM muscle_groups WHERE name = CAST(:muscle AS VARCHAR(100))
                        AND NOT EXISTS (
                            SELECT 1 FROM exercise_muscles
                            WHERE exercise_id = :exercise_id AND muscle_group_id = muscle_groups.id
                              AND role = CAST(:role AS VARCHAR(20))
                        )
                        """
                    ),
                    {"exercise_id": exercise_id, "muscle": muscle_name, "role": role},
                )


def downgrade():
    # Keep seeded exercises and links: users may already have referenced them
    # from workouts after this migration. Removing them would orphan content.
    pass
