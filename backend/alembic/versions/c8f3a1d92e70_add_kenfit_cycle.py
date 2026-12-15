"""Add optional menstrual-cycle tracking data."""

import sqlalchemy as sa

from alembic import op

revision = "c8f3a1d92e70"
down_revision = "b37a84d915c2"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "cycle_settings",
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
        ),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("average_cycle_length", sa.Integer(), nullable=False, server_default="28"),
        sa.Column("average_period_length", sa.Integer(), nullable=False, server_default="5"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "cycle_periods",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.UniqueConstraint("user_id", "start_date", name="uq_cycle_period_user_start"),
    )
    op.create_index("ix_cycle_periods_user_id", "cycle_periods", ["user_id"])
    op.create_table(
        "cycle_daily_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("recorded_on", sa.Date(), nullable=False),
        sa.Column("symptoms", sa.JSON(), nullable=False),
        sa.Column("energy_level", sa.Integer(), nullable=True),
        sa.Column("pain_level", sa.Integer(), nullable=True),
        sa.UniqueConstraint("user_id", "recorded_on", name="uq_cycle_daily_user_date"),
    )
    op.create_index("ix_cycle_daily_logs_user_id", "cycle_daily_logs", ["user_id"])


def downgrade():
    op.drop_index("ix_cycle_daily_logs_user_id", table_name="cycle_daily_logs")
    op.drop_table("cycle_daily_logs")
    op.drop_index("ix_cycle_periods_user_id", table_name="cycle_periods")
    op.drop_table("cycle_periods")
    op.drop_table("cycle_settings")
