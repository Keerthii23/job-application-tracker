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
    """Render the authenticated user's dashboard."""
    return render_template("dashboard.html", user=current_user)


@main_bp.route("/reports")
@login_required
def reports():
    """Render visual reports and charts page."""
    return render_template("reports.html")


@main_bp.route("/reports/data")
@login_required
def reports_data():
    """Return JSON chart data for the authenticated user."""
    rows = (
        db.session.query(JobApplication.status, func.count(JobApplication.id))
        .filter_by(user_id=current_user.id)
        .group_by(JobApplication.status)
        .all()
    )
    counts_map = dict(rows)
    return jsonify(
        {
            "labels": list(APPLICATION_STATUSES),
            "counts": [counts_map.get(s, 0) for s in APPLICATION_STATUSES],
        }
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
