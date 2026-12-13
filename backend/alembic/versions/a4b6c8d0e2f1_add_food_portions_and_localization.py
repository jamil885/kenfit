"""Add localized food names and food-specific portions."""

import sqlalchemy as sa

from alembic import op


revision = "a4b6c8d0e2f1"
down_revision = "81025b299a1e"
branch_labels = None
depends_on = None

FK_PORTION = "fk_meal_entries_portion_id_food_portions"


def upgrade() -> None:
    op.add_column("foods", sa.Column("name_es", sa.String(250), nullable=True))
    op.add_column("foods", sa.Column("category_es", sa.String(100), nullable=True))
    op.create_table(
        "food_portions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "food_id",
            sa.Integer(),
            sa.ForeignKey("foods.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("name_es", sa.String(150), nullable=True),
        sa.Column("grams", sa.Float(), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("source_portion_id", sa.String(50), nullable=True),
        sa.CheckConstraint("grams > 0", name="ck_food_portion_grams_positive"),
    )
    op.create_index("ix_food_portions_food", "food_portions", ["food_id"])
    op.create_index(
        "uq_food_portion_source",
        "food_portions",
        ["food_id", "source_portion_id"],
        unique=True,
    )

    portion_columns = (
        sa.Column("portion_id", sa.Integer(), nullable=True),
        sa.Column("portion_name", sa.String(150), nullable=True),
        sa.Column("quantity", sa.Float(), nullable=True),
    )
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("meal_entries") as batch_op:
            for column in portion_columns:
                batch_op.add_column(column)
            batch_op.create_foreign_key(
                FK_PORTION,
                "food_portions",
                ["portion_id"],
                ["id"],
                ondelete="SET NULL",
            )
    else:
        for column in portion_columns:
            op.add_column("meal_entries", column)
        op.create_foreign_key(
            FK_PORTION,
            "meal_entries",
            "food_portions",
            ["portion_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("meal_entries") as batch_op:
            batch_op.drop_constraint(FK_PORTION, type_="foreignkey")
            for column in ("quantity", "portion_name", "portion_id"):
                batch_op.drop_column(column)
    else:
        op.drop_constraint(FK_PORTION, "meal_entries", type_="foreignkey")
        for column in ("quantity", "portion_name", "portion_id"):
            op.drop_column(column)

    op.drop_index("uq_food_portion_source", table_name="food_portions")
    op.drop_index("ix_food_portions_food", table_name="food_portions")
    op.drop_table("food_portions")
    op.drop_column("foods", "category_es")
    op.drop_column("foods", "name_es")
