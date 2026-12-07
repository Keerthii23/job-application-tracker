"""Add activity_logs table

Revision ID: 59bdaede5e52
Revises:
Create Date: 2026-12-07 15:57:36.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "59bdaede5e52"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("details", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["job_applications.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_activity_logs_application_id", "activity_logs", ["application_id"])
    op.create_index("ix_activity_logs_user_id", "activity_logs", ["user_id"])


def downgrade():
    op.drop_index("ix_activity_logs_user_id", table_name="activity_logs")
    op.drop_index("ix_activity_logs_application_id", table_name="activity_logs")
    op.drop_table("activity_logs")
