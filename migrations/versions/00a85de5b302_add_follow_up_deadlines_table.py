"""Add follow_up_deadlines table

Revision ID: 00a85de5b302
Revises:
Create Date: 2026-12-07 15:55:14.000000

"""
from alembic import op
import sqlalchemy as sa


revision = "00a85de5b302"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "follow_up_deadlines",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("application_id", sa.Integer(), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(length=250), nullable=False),
        sa.Column("is_done", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["application_id"], ["job_applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_follow_up_deadlines_application_id", "follow_up_deadlines", ["application_id"])
    op.create_index("ix_follow_up_deadlines_user_id", "follow_up_deadlines", ["user_id"])


def downgrade():
    op.drop_index("ix_follow_up_deadlines_user_id", table_name="follow_up_deadlines")
    op.drop_index("ix_follow_up_deadlines_application_id", table_name="follow_up_deadlines")
    op.drop_table("follow_up_deadlines")
