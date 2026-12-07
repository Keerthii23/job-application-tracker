from datetime import datetime, timezone

from app import db


class FollowUpDeadline(db.Model):
    """Follow-up deadline linked to a user's job application."""

    __tablename__ = "follow_up_deadlines"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    application_id = db.Column(
        db.Integer,
        db.ForeignKey("job_applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    due_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(250), nullable=False)
    is_done = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    application = db.relationship("JobApplication", backref="deadlines", lazy=True)

    def __repr__(self) -> str:
        return f"<FollowUpDeadline {self.due_date} - {self.description}>"
