"""Add traceable nutrition catalog metadata and nutrients."""

import sqlalchemy as sa

from alembic import op

revision = "e4f1b9c2a7d3"
down_revision = "c8f3a1d92e70"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("foods") as batch_op:
        batch_op.alter_column(
            "name", existing_type=sa.String(100), type_=sa.String(250), existing_nullable=False
        )
        batch_op.add_column(sa.Column("category", sa.String(100), nullable=True))
        batch_op.add_column(sa.Column("preparation", sa.String(100), nullable=True))
        batch_op.add_column(sa.Column("region", sa.String(100), nullable=True))
        batch_op.add_column(
            sa.Column("data_quality", sa.String(20), nullable=False, server_default="estimated")
        )
        batch_op.add_column(
            sa.Column("nutrient_basis", sa.String(20), nullable=False, server_default="per_100g")
        )
        batch_op.add_column(sa.Column("energy_method", sa.String(30), nullable=True))
        batch_op.add_column(sa.Column("source_dataset", sa.String(80), nullable=True))
        batch_op.add_column(sa.Column("source_food_id", sa.String(50), nullable=True))
        batch_op.add_column(sa.Column("source_url", sa.String(500), nullable=True))
        batch_op.add_column(sa.Column("source_version", sa.String(40), nullable=True))
        batch_op.add_column(sa.Column("imported_at", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("aliases", sa.JSON(), nullable=True))
        batch_op.add_column(sa.Column("fiber_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("sugars_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("saturated_fat_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("sodium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("cholesterol_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("potassium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("calcium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("iron_mg", sa.Float(), nullable=True))
        batch_op.create_check_constraint(
            "ck_food_data_quality",
            "data_quality IN ('analytical', 'reference', 'calculated', 'label', 'estimated', 'user_provided')",
        )
        batch_op.create_check_constraint(
            "ck_food_optional_nutrients_nonnegative",
            "COALESCE(fiber_g, 0) >= 0 AND COALESCE(sugars_g, 0) >= 0 "
            "AND COALESCE(saturated_fat_g, 0) >= 0 AND COALESCE(sodium_mg, 0) >= 0 "
            "AND COALESCE(cholesterol_mg, 0) >= 0 AND COALESCE(potassium_mg, 0) >= 0 "
            "AND COALESCE(calcium_mg, 0) >= 0 AND COALESCE(iron_mg, 0) >= 0",
        )
        batch_op.create_index("ix_foods_category", ["category"])
        batch_op.create_index("ix_foods_data_quality", ["data_quality"])
        batch_op.create_index("ix_foods_preparation", ["preparation"])
        batch_op.create_index("ix_foods_region", ["region"])
        batch_op.create_index(
            "uq_food_source_record", ["source_dataset", "source_food_id"], unique=True
        )

    op.execute(
        "UPDATE foods SET "
        "data_quality = CASE WHEN source = 'SYSTEM' THEN 'estimated' ELSE 'user_provided' END, "
        "source_dataset = CASE WHEN source = 'SYSTEM' THEN 'LEGACY_DEMO' ELSE 'USER_ENTRY' END "
        "WHERE source_dataset IS NULL"
    )
    with op.batch_alter_table("meal_entries") as batch_op:
        batch_op.alter_column(
            "food_name", existing_type=sa.String(100), type_=sa.String(250), existing_nullable=False
        )
        batch_op.add_column(sa.Column("fiber_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("sugars_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("saturated_fat_g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("sodium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("cholesterol_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("potassium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("calcium_mg", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("iron_mg", sa.Float(), nullable=True))


def downgrade():
    with op.batch_alter_table("meal_entries") as batch_op:
        for column in (
            "iron_mg",
            "calcium_mg",
            "potassium_mg",
            "cholesterol_mg",
            "sodium_mg",
            "saturated_fat_g",
            "sugars_g",
            "fiber_g",
        ):
            batch_op.drop_column(column)
        batch_op.alter_column(
            "food_name", existing_type=sa.String(250), type_=sa.String(100), existing_nullable=False
        )
    with op.batch_alter_table("foods") as batch_op:
        batch_op.drop_index("uq_food_source_record")
        batch_op.drop_index("ix_foods_region")
        batch_op.drop_index("ix_foods_preparation")
        batch_op.drop_index("ix_foods_data_quality")
        batch_op.drop_index("ix_foods_category")
        batch_op.drop_constraint("ck_food_optional_nutrients_nonnegative", type_="check")
        batch_op.drop_constraint("ck_food_data_quality", type_="check")
        for column in (
            "iron_mg",
            "calcium_mg",
            "potassium_mg",
            "cholesterol_mg",
            "sodium_mg",
            "saturated_fat_g",
            "sugars_g",
            "fiber_g",
            "aliases",
            "imported_at",
            "source_version",
            "source_url",
            "source_food_id",
            "source_dataset",
            "energy_method",
            "nutrient_basis",
            "data_quality",
            "region",
            "preparation",
            "category",
        ):
            batch_op.drop_column(column)
        batch_op.alter_column(
            "name", existing_type=sa.String(250), type_=sa.String(100), existing_nullable=False
        )
