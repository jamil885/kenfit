"""Add localized food names and food-specific portions."""
from alembic import op
import sqlalchemy as sa

revision = "a4b6c8d0e2f1"
down_revision = "81025b299a1e"
branch_labels = None
depends_on = None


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
    op.add_column("meal_entries", sa.Column("portion_id", sa.Integer(), sa.ForeignKey("food_portions.id", ondelete="SET NULL"), nullable=True))
    op.add_column("meal_entries", sa.Column("portion_name", sa.String(150), nullable=True))
    op.add_column("meal_entries", sa.Column("quantity", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("meal_entries", "quantity")
    op.drop_column("meal_entries", "portion_name")
    op.drop_column("meal_entries", "portion_id")
    op.drop_index("uq_food_portion_source", table_name="food_portions")
    op.drop_index("ix_food_portions_food", table_name="food_portions")
    op.drop_table("food_portions")
    op.drop_column("foods", "category_es")
    op.drop_column("foods", "name_es")
