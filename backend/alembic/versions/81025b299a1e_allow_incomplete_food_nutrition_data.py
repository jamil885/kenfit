"""Allow incomplete food nutrition data.

Revision ID: 81025b299a1e
Revises: e4f1b9c2a7d3
"""

import sqlalchemy as sa

from alembic import op

revision = "81025b299a1e"
down_revision = "e4f1b9c2a7d3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Batch mode supports PostgreSQL and SQLite constraint changes.
    # SQLite rebuilds the table when constraints are changed.
    # Keep constraint and nullability changes in one batch operation.
    with op.batch_alter_table("foods") as batch_op:
        batch_op.drop_constraint("ck_food_macros", type_="check")
        for column in ("calories", "protein_g", "carbs_g", "fat_g"):
            batch_op.alter_column(
                column,
                existing_type=sa.Float(),
                existing_nullable=False,
                nullable=True,
            )
        # Preserve non-negative validation for every value that is present.
        batch_op.create_check_constraint(
            "ck_food_macros",
            """
            (calories IS NULL OR calories >= 0)
            AND (protein_g IS NULL OR protein_g >= 0)
            AND (carbs_g IS NULL OR carbs_g >= 0)
            AND (fat_g IS NULL OR fat_g >= 0)
            """,
        )


def downgrade() -> None:
    # Refuse rollback if incomplete foods exist; never invent missing macros.
    connection = op.get_bind()
    incomplete_foods = connection.execute(
        sa.text(
            """
            SELECT COUNT(*)
            FROM foods
            WHERE calories IS NULL
               OR protein_g IS NULL
               OR carbs_g IS NULL
               OR fat_g IS NULL
            """
        )
    ).scalar_one()

    if incomplete_foods:
        raise RuntimeError(
            f"Cannot downgrade: {incomplete_foods} foods have incomplete macros."
        )

    with op.batch_alter_table("foods") as batch_op:
        batch_op.drop_constraint("ck_food_macros", type_="check")
        for column in ("calories", "protein_g", "carbs_g", "fat_g"):
            batch_op.alter_column(
                column,
                existing_type=sa.Float(),
                existing_nullable=True,
                nullable=False,
            )
        batch_op.create_check_constraint(
            "ck_food_macros",
            """
            calories >= 0
            AND protein_g >= 0
            AND carbs_g >= 0
            AND fat_g >= 0
            """,
        )
