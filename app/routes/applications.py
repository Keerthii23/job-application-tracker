from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.application import JobApplicationForm
from app.forms.note import ApplicationNoteForm
from app.models.job_application import JobApplication
from app.models.note import ApplicationNote

applications_bp = Blueprint("applications", __name__, url_prefix="/applications")


def _get_owned_application_or_404(application_id: int) -> JobApplication:
    """Fetch a job application by ID and enforce user ownership."""
    application = db.session.get(JobApplication, application_id)
    if application is None:
        abort(404)
    if application.user_id != current_user.id:
        abort(403)
    return application


def _get_owned_note_or_404(application: JobApplication, note_id: int) -> ApplicationNote:
    """Fetch a note belonging to the application and current user."""
    note = db.session.get(ApplicationNote, note_id)
    if note is None or note.application_id != application.id:
        abort(404)
    if note.user_id != current_user.id:
        abort(403)
    return note


@applications_bp.route("/")
@login_required
def list_applications():
    """List all job applications belonging to the current user."""
    applications = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.application_date.desc(), JobApplication.id.desc())
        .all()
    )
    return render_template("applications/list.html", applications=applications)


@applications_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_application():
    """Create a new job application for the current user."""
    form = JobApplicationForm()
    if form.validate_on_submit():
        application = JobApplication(
            user_id=current_user.id,
            company_name=form.company_name.data.strip(),
            job_title=form.job_title.data.strip(),
            location=form.location.data.strip() if form.location.data else None,
            salary=form.salary.data.strip() if form.salary.data else None,
            job_url=form.job_url.data.strip() if form.job_url.data else None,
            application_date=form.application_date.data,
        )
        db.session.add(application)
        db.session.commit()
        flash("Job application added.", "success")
        return redirect(url_for("applications.view_application", application_id=application.id))

    return render_template(
        "applications/form.html",
        form=form,
        title="Add Job Application",
    )


@applications_bp.route("/<int:application_id>")
@login_required
def view_application(application_id: int):
    """View details of a single job application."""
    application = _get_owned_application_or_404(application_id)
    note_form = ApplicationNoteForm()
    return render_template(
        "applications/detail.html",
        application=application,
        note_form=note_form,
    )


@applications_bp.route("/<int:application_id>/notes", methods=["POST"])
@login_required
def add_note(application_id: int):
    """Add a note to a job application."""
    application = _get_owned_application_or_404(application_id)
    form = ApplicationNoteForm()
    if form.validate_on_submit():
        note = ApplicationNote(
            application_id=application.id,
            user_id=current_user.id,
            content=form.content.data.strip(),
        )
        db.session.add(note)
        db.session.commit()
        flash("Note added.", "success")
    else:
        flash("Note content cannot be empty.", "danger")
    return redirect(url_for("applications.view_application", application_id=application.id))


@applications_bp.route("/<int:application_id>/notes/<int:note_id>/edit", methods=["GET", "POST"])
@login_required
def edit_note(application_id: int, note_id: int):
    """Edit an existing note on a job application."""
    application = _get_owned_application_or_404(application_id)
    note = _get_owned_note_or_404(application, note_id)
    form = ApplicationNoteForm(obj=note)

    if form.validate_on_submit():
        note.content = form.content.data.strip()
        db.session.commit()
        flash("Note updated.", "success")
        return redirect(url_for("applications.view_application", application_id=application.id))

    return render_template(
        "applications/edit_note.html",
        application=application,
        note=note,
        form=form,
    )


@applications_bp.route("/<int:application_id>/notes/<int:note_id>/delete", methods=["POST"])
@login_required
def delete_note(application_id: int, note_id: int):
    """Delete a note from a job application."""
    application = _get_owned_application_or_404(application_id)
    note = _get_owned_note_or_404(application, note_id)
    db.session.delete(note)
    db.session.commit()
    flash("Note deleted.", "info")
    return redirect(url_for("applications.view_application", application_id=application.id))


@applications_bp.route("/<int:application_id>/edit", methods=["GET", "POST"])
@login_required
def edit_application(application_id: int):
    """Edit an existing job application."""
    application = _get_owned_application_or_404(application_id)
    form = JobApplicationForm(obj=application)

    if form.validate_on_submit():
        application.company_name = form.company_name.data.strip()
        application.job_title = form.job_title.data.strip()
        application.location = form.location.data.strip() if form.location.data else None
        application.salary = form.salary.data.strip() if form.salary.data else None
        application.job_url = form.job_url.data.strip() if form.job_url.data else None
        application.application_date = form.application_date.data
        db.session.commit()
        flash("Job application updated.", "success")
        return redirect(url_for("applications.view_application", application_id=application.id))

    return render_template(
        "applications/form.html",
        form=form,
        title="Edit Job Application",
        application=application,
    )


@applications_bp.route("/<int:application_id>/delete", methods=["POST"])
@login_required
def delete_application(application_id: int):
    """Delete a job application."""
    application = _get_owned_application_or_404(application_id)
    db.session.delete(application)
    db.session.commit()
    flash("Job application deleted.", "info")
    return redirect(url_for("applications.list_applications"))
