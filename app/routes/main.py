from flask import Blueprint, flash, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.forms.profile import ProfileForm
from app.models.job_application import APPLICATION_STATUSES, JobApplication

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render the application homepage."""
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Render the authenticated user's dashboard with application statistics."""
    total_applications = JobApplication.query.filter_by(user_id=current_user.id).count()

    rows = (
        db.session.query(JobApplication.status, func.count(JobApplication.id))
        .filter_by(user_id=current_user.id)
        .group_by(JobApplication.status)
        .all()
    )
    counts_map = dict(rows)
    status_counts = {status: counts_map.get(status, 0) for status in APPLICATION_STATUSES}

    recent_applications = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.application_date.desc(), JobApplication.id.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "dashboard.html",
        user=current_user,
        total_applications=total_applications,
        status_counts=status_counts,
        recent_applications=recent_applications,
    )


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """View and update the authenticated user's profile."""
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.name = form.name.data.strip()
        current_user.email = form.email.data.strip().lower()
        db.session.commit()
        flash("Your profile has been updated.", "success")
        return redirect(url_for("main.profile"))

    return render_template("profile.html", form=form, user=current_user)


@main_bp.route("/health")
def health_check():
    """Return application health status."""
    return jsonify({"status": "ok"}), 200
