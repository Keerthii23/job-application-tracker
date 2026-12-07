from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.deadline import FollowUpDeadlineForm
from app.models.deadline import FollowUpDeadline
from app.models.job_application import JobApplication

deadlines_bp = Blueprint("deadlines", __name__, url_prefix="/deadlines")


def _get_owned_deadline_or_404(deadline_id: int) -> FollowUpDeadline:
    deadline = db.session.get(FollowUpDeadline, deadline_id)
    if deadline is None:
        abort(404)
    if deadline.user_id != current_user.id:
        abort(403)
    return deadline


@deadlines_bp.route("/")
@login_required
def list_deadlines():
    """List follow-up deadlines for the current user."""
    deadlines = (
        FollowUpDeadline.query.filter_by(user_id=current_user.id)
        .order_by(FollowUpDeadline.is_done.asc(), FollowUpDeadline.due_date.asc())
        .all()
    )
    return render_template("deadlines/list.html", deadlines=deadlines)


@deadlines_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_deadline():
    """Create a follow-up deadline."""
    form = FollowUpDeadlineForm()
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

        deadline = FollowUpDeadline(
            user_id=current_user.id,
            application_id=app_obj.id,
            due_date=form.due_date.data,
            description=form.description.data.strip(),
        )
        db.session.add(deadline)
        db.session.commit()
        flash("Follow-up deadline added.", "success")
        return redirect(url_for("deadlines.list_deadlines"))

    return render_template("deadlines/form.html", form=form, title="Add Follow-up Deadline")


@deadlines_bp.route("/<int:deadline_id>/toggle", methods=["POST"])
@login_required
def toggle_deadline(deadline_id: int):
    """Toggle completion status of a follow-up deadline."""
    deadline = _get_owned_deadline_or_404(deadline_id)
    deadline.is_done = not deadline.is_done
    db.session.commit()
    flash("Deadline updated.", "info")
    return redirect(url_for("deadlines.list_deadlines"))


@deadlines_bp.route("/<int:deadline_id>/delete", methods=["POST"])
@login_required
def delete_deadline(deadline_id: int):
    """Delete a follow-up deadline."""
    deadline = _get_owned_deadline_or_404(deadline_id)
    db.session.delete(deadline)
    db.session.commit()
    flash("Deadline deleted.", "info")
    return redirect(url_for("deadlines.list_deadlines"))
