from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.reminder import ReminderForm
from app.models.job_application import JobApplication
from app.models.reminder import Reminder

reminders_bp = Blueprint("reminders", __name__, url_prefix="/reminders")


def _get_owned_reminder_or_404(reminder_id: int) -> Reminder:
    reminder = db.session.get(Reminder, reminder_id)
    if reminder is None:
        abort(404)
    if reminder.user_id != current_user.id:
        abort(403)
    return reminder


@reminders_bp.route("/")
@login_required
def list_reminders():
    """List reminders for the current user."""
    reminders = (
        Reminder.query.filter_by(user_id=current_user.id)
        .order_by(Reminder.is_completed.asc(), Reminder.remind_at.asc())
        .all()
    )
    return render_template("reminders/list.html", reminders=reminders)


@reminders_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_reminder():
    """Create a new reminder."""
    form = ReminderForm()
    apps = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.company_name.asc())
        .all()
    )
    form.application_id.choices = [(0, "— None —")] + [
        (a.id, f"{a.company_name} - {a.job_title}") for a in apps
    ]

    if form.validate_on_submit():
        selected_app_id = form.application_id.data if form.application_id.data else None
        if selected_app_id:
            app_obj = db.session.get(JobApplication, selected_app_id)
            if app_obj is None or app_obj.user_id != current_user.id:
                abort(403)

        reminder = Reminder(
            user_id=current_user.id,
            application_id=selected_app_id,
            title=form.title.data.strip(),
            remind_at=form.remind_at.data,
        )
        db.session.add(reminder)
        db.session.commit()
        flash("Reminder created.", "success")
        return redirect(url_for("reminders.list_reminders"))

    return render_template("reminders/form.html", form=form, title="Add Reminder")


@reminders_bp.route("/<int:reminder_id>/toggle", methods=["POST"])
@login_required
def toggle_reminder(reminder_id: int):
    """Toggle completion status of a reminder."""
    reminder = _get_owned_reminder_or_404(reminder_id)
    reminder.is_completed = not reminder.is_completed
    db.session.commit()
    flash("Reminder updated.", "info")
    return redirect(url_for("reminders.list_reminders"))


@reminders_bp.route("/<int:reminder_id>/delete", methods=["POST"])
@login_required
def delete_reminder(reminder_id: int):
    """Delete a reminder."""
    reminder = _get_owned_reminder_or_404(reminder_id)
    db.session.delete(reminder)
    db.session.commit()
    flash("Reminder deleted.", "info")
    return redirect(url_for("reminders.list_reminders"))
