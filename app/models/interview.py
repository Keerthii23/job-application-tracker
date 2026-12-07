from datetime import datetime, timezone

from app import db

INTERVIEW_TYPES = ("Phone Screen", "Technical", "Behavioral", "Onsite", "Final")


class Interview(db.Model):
    """Scheduled interview linked to a user's job application."""

    __tablename__ = "interviews"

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
    scheduled_at = db.Column(db.DateTime, nullable=False)
    interview_type = db.Column(db.String(50), nullable=False, default="Phone Screen")
    location_or_link = db.Column(db.String(300), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    application = db.relationship("JobApplication", backref="interviews", lazy=True)

    def __repr__(self) -> str:
        return f"<Interview {self.interview_type} at {self.scheduled_at}>"
