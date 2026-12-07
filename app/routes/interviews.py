from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.interview import InterviewForm
from app.models.interview import Interview
from app.models.job_application import JobApplication

interviews_bp = Blueprint("interviews", __name__, url_prefix="/interviews")


@interviews_bp.route("/")
@login_required
def list_interviews():
    """List scheduled interviews for the current user."""
    interviews = (
        Interview.query.filter_by(user_id=current_user.id)
        .order_by(Interview.scheduled_at.asc())
        .all()
    )
    return render_template("interviews/list.html", interviews=interviews)


@interviews_bp.route("/new", methods=["GET", "POST"])
@login_required
def schedule_interview():
    """Schedule a new interview for one of the current user's applications."""
    form = InterviewForm()
    apps = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.company_name.asc())
        .all()
    )
    form.application_id.choices = [
        (a.id, f"{a.company_name} - {a.job_title}") for a in apps
    ]

    if form.validate_on_submit():
        app_obj = db.session.get(JobApplication, form.application_id.data)
        if app_obj is None or app_obj.user_id != current_user.id:
            abort(403)

        interview = Interview(
            user_id=current_user.id,
            application_id=app_obj.id,
            scheduled_at=form.scheduled_at.data,
            interview_type=form.interview_type.data,
            location_or_link=form.location_or_link.data.strip() if form.location_or_link.data else None,
            notes=form.notes.data.strip() if form.notes.data else None,
        )
        db.session.add(interview)
        db.session.commit()
        flash("Interview scheduled.", "success")
        return redirect(url_for("interviews.list_interviews"))

    return render_template("interviews/form.html", form=form, title="Schedule Interview")
