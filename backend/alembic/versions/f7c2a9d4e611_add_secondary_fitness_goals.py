"""Add secondary fitness goals to profiles.

Revision ID: f7c2a9d4e611
Revises: e6f8c2a91d40
Create Date: 2026-12-28
"""
import sqlalchemy as sa

from alembic import op

revision = "f7c2a9d4e611"
down_revision = "e6f8c2a91d40"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "fitness_profiles",
        sa.Column(
            "secondary_goals",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )


def downgrade():
    op.drop_column("fitness_profiles", "secondary_goals")
