"""Add localized food names and food-specific portions."""
from alembic import op
import sqlalchemy as sa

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
        sa.Column("food_id", sa.Integer(), sa.ForeignKey("foods.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("name_es", sa.String(150), nullable=True),
        sa.Column("grams", sa.Float(), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("source_portion_id", sa.String(50), nullable=True),
        sa.CheckConstraint("grams > 0", name="ck_food_portion_grams_positive"),
    )
    op.create_index("ix_food_portions_food", "food_portions", ["food_id"])
    op.create_index("uq_food_portion_source", "food_portions", ["food_id", "source_portion_id"], unique=True)

    portion_id_column = sa.Column("portion_id", sa.Integer(), nullable=True)
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("meal_entries") as batch_op:
            batch_op.add_column(portion_id_column)
            batch_op.add_column(sa.Column("portion_name", sa.String(150), nullable=True))
            batch_op.add_column(sa.Column("quantity", sa.Float(), nullable=True))
            batch_op.create_foreign_key(
                FK_PORTION, "food_portions", ["portion_id"], ["id"], ondelete="SET NULL"
            )
    else:
        op.add_column("meal_entries", portion_id_column)
        op.add_column("meal_entries", sa.Column("portion_name", sa.String(150), nullable=True))
        op.add_column("meal_entries", sa.Column("quantity", sa.Float(), nullable=True))
        op.create_foreign_key(
            FK_PORTION, "meal_entries", "food_portions", ["portion_id"], ["id"], ondelete="SET NULL"
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("meal_entries") as batch_op:
            batch_op.drop_constraint(FK_PORTION, type_="foreignkey")
            batch_op.drop_column("quantity")
            batch_op.drop_column("portion_name")
            batch_op.drop_column("portion_id")
    else:
        op.drop_constraint(FK_PORTION, "meal_entries", type_="foreignkey")
        op.drop_column("meal_entries", "quantity")
        op.drop_column("meal_entries", "portion_name")
        op.drop_column("meal_entries", "portion_id")
    op.drop_index("uq_food_portion_source", table_name="food_portions")
    op.drop_index("ix_food_portions_food", table_name="food_portions")
    op.drop_table("food_portions")
    op.drop_column("foods", "category_es")
    op.drop_column("foods", "name_es")
