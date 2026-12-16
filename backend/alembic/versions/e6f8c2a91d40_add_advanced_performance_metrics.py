"""Add unified multisport performance metrics to workout logs.

All columns are nullable to preserve existing workout history.
"""
import sqlalchemy as sa

from alembic import op

revision = "e6f8c2a91d40"
down_revision = "d4a9c21e7b30"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("workout_logs", sa.Column("distance_meters", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("session_rpe", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("average_heart_rate_bpm", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("max_heart_rate_bpm", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("average_power_w", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("normalized_power_w", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("average_cadence_rpm", sa.Float(), nullable=True))
    op.add_column("workout_logs", sa.Column("elevation_gain_m", sa.Float(), nullable=True))


def downgrade():
    op.drop_column("workout_logs", "elevation_gain_m")
    op.drop_column("workout_logs", "average_cadence_rpm")
    op.drop_column("workout_logs", "normalized_power_w")
    op.drop_column("workout_logs", "average_power_w")
    op.drop_column("workout_logs", "max_heart_rate_bpm")
    op.drop_column("workout_logs", "average_heart_rate_bpm")
    op.drop_column("workout_logs", "session_rpe")
    op.drop_column("workout_logs", "distance_meters")
