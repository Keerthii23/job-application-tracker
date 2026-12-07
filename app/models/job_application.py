from datetime import datetime, timezone

from app import db

APPLICATION_STATUSES = (
    "Applied",
    "Screening",
    "Interview",
    "Offer",
    "Rejected",
    "Withdrawn",
)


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
    status = db.Column(
        db.String(30),
        nullable=False,
        default="Applied",
        server_default="Applied",
    )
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

    status_history = db.relationship(
        "ApplicationStatusHistory",
        backref="application",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="ApplicationStatusHistory.changed_at.desc(), ApplicationStatusHistory.id.desc()",
    )

    def __repr__(self) -> str:
        return f"<JobApplication {self.company_name} - {self.job_title}>"
