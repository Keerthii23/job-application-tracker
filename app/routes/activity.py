from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app import db
from app.models.activity import ActivityLog

activity_bp = Blueprint("activity", __name__, url_prefix="/activity")


def log_activity(user_id: int, action: str, details: str, application_id: int | None = None) -> None:
    """Record an activity log entry for a user."""
    db.session.add(
        ActivityLog(
            user_id=user_id,
            application_id=application_id,
            action=action,
            details=details[:255],
        )
    )


@activity_bp.route("/")
@login_required
def list_activity():
    """Display chronological activity history for the current user."""
    logs = (
        ActivityLog.query.filter_by(user_id=current_user.id)
        .order_by(ActivityLog.created_at.desc(), ActivityLog.id.desc())
        .all()
    )
    return render_template("activity/list.html", logs=logs)
