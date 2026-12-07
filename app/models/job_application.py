from datetime import datetime, timezone

from app import db


class JobApplication(db.Model):
    """Job application record belonging to a user."""

    __tablename__ = "job_applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_name = db.Column(db.String(150), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=True)
    salary = db.Column(db.String(100), nullable=True)
    job_url = db.Column(db.String(500), nullable=True)
    application_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    notes = db.relationship(
        "ApplicationNote",
        backref="application",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="ApplicationNote.created_at.desc(), ApplicationNote.id.desc()",
    )

    def __repr__(self) -> str:
        return f"<JobApplication {self.company_name} - {self.job_title}>"
