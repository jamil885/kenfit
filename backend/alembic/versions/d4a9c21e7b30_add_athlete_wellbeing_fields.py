"""Add athlete-readiness fields to optional cycle wellbeing logs.

These fields support symptom-led individual training adjustments. They are
self-reported wellness signals, not clinical measurements or diagnoses.
"""
import sqlalchemy as sa

from alembic import op

revision = "d4a9c21e7b30"
down_revision = "c8f3a1d92e70"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "cycle_daily_logs",
        sa.Column("training_readiness", sa.Integer(), nullable=True),
    )
    op.add_column(
        "cycle_daily_logs",
        sa.Column("sleep_quality", sa.Integer(), nullable=True),
    )
    op.add_column(
        "cycle_daily_logs",
        sa.Column("stress_level", sa.Integer(), nullable=True),
    )
    op.add_column(
        "cycle_daily_logs",
        sa.Column("recovery_level", sa.Integer(), nullable=True),
    )
    op.add_column(
        "cycle_daily_logs",
        sa.Column("symptom_impact", sa.Integer(), nullable=True),
    )


def downgrade():
    op.drop_column("cycle_daily_logs", "symptom_impact")
    op.drop_column("cycle_daily_logs", "recovery_level")
    op.drop_column("cycle_daily_logs", "stress_level")
    op.drop_column("cycle_daily_logs", "sleep_quality")
    op.drop_column("cycle_daily_logs", "training_readiness")
