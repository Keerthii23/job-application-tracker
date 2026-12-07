
from datetime import date, datetime, timezone

from app import db


APPLICATION_STATUSES = [
    "Applied",
    "Screening",
    "Interview",
    "Offer",
    "Rejected",
    "Withdrawn",
]


class JobApplication(db.Model):
    """A job application belonging to a user."""

    __tablename__ = "job_applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    company_name = db.Column(db.String(150), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=True)
    salary = db.Column(db.String(100), nullable=True)
    job_url = db.Column(db.String(500), nullable=True)
    application_date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(
        db.String(50),
        nullable=False,
        default="Applied",
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    notes = db.relationship(
        "ApplicationNote",
        backref="application",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="ApplicationNote.created_at.desc(), ApplicationNote.id.desc()",
    )

    status_history = db.relationship(
        "ApplicationStatusHistory",
        backref="application",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="ApplicationStatusHistory.changed_at.desc(), ApplicationStatusHistory.id.desc()",
    )

    def __repr__(self):
        return (
            f"<JobApplication {self.company_name} - "
            f"{self.job_title}>"
        )
