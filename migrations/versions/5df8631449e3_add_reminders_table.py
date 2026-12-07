"""Add reminders table

Revision ID: 5df8631449e3
Revises:
Create Date: 2026-12-07 15:42:14.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "5df8631449e3"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "reminders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("remind_at", sa.DateTime(), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["job_applications.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_reminders_application_id", "reminders", ["application_id"])
    op.create_index("ix_reminders_user_id", "reminders", ["user_id"])


def downgrade():
    op.drop_index("ix_reminders_user_id", table_name="reminders")
    op.drop_index("ix_reminders_application_id", table_name="reminders")
    op.drop_table("reminders")
