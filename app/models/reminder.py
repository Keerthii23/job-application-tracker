from datetime import datetime, timezone

from app import db


class Reminder(db.Model):
    """User reminder optionally linked to a job application."""

    __tablename__ = "reminders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    application_id = db.Column(
        db.Integer,
        db.ForeignKey("job_applications.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title = db.Column(db.String(200), nullable=False)
    remind_at = db.Column(db.DateTime, nullable=False)
    is_completed = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    application = db.relationship("JobApplication", backref="reminders", lazy=True)

    def __repr__(self) -> str:
        return f"<Reminder {self.title}>"
