
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from app import db
from app.forms.application import JobApplicationForm, StatusUpdateForm
from app.forms.note import ApplicationNoteForm
from app.models.job_application import APPLICATION_STATUSES, JobApplication
from app.models.note import ApplicationNote
from app.models.status_history import ApplicationStatusHistory

applications_bp = Blueprint("applications", __name__, url_prefix="/applications")


def _get_owned_application_or_404(application_id: int) -> JobApplication:
    """Fetch a job application by ID and enforce user ownership."""
    application = db.session.get(JobApplication, application_id)
    if application is None:
        abort(404)
    if application.user_id != current_user.id:
        abort(403)
    return application


def _get_owned_note_or_404(
    application: JobApplication, note_id: int
) -> ApplicationNote:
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
    """List applications belonging to the current user, with search and filters."""
    search_query = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip()
    company_filter = request.args.get("company", "").strip()
    date_from_str = request.args.get("date_from", "").strip()
    date_to_str = request.args.get("date_to", "").strip()

    query = JobApplication.query.filter_by(user_id=current_user.id)

    if len(search_query) > 100:
        flash("Search query is too long (maximum 100 characters).", "warning")
        search_query = search_query[:100]

    if search_query:
        pattern = f"%{search_query}%"
        query = query.filter(
            or_(
                JobApplication.company_name.ilike(pattern),
                JobApplication.job_title.ilike(pattern),
            )
        )

    if status_filter and status_filter in APPLICATION_STATUSES:
        query = query.filter(JobApplication.status == status_filter)

    if company_filter:
        query = query.filter(JobApplication.company_name.ilike(f"%{company_filter}%"))

    if date_from_str:
        try:
            query = query.filter(JobApplication.application_date >= date.fromisoformat(date_from_str))
        except ValueError:
            flash("Invalid start date filter.", "warning")

    if date_to_str:
        try:
            query = query.filter(JobApplication.application_date <= date.fromisoformat(date_to_str))
        except ValueError:
            flash("Invalid end date filter.", "warning")

    applications = query.order_by(
        JobApplication.application_date.desc(),
        JobApplication.id.desc(),
    ).all()
    return render_template(
        "applications/list.html",
        applications=applications,
        search_query=search_query,
        status_filter=status_filter,
        company_filter=company_filter,
        date_from=date_from_str,
        date_to=date_to_str,
        statuses=APPLICATION_STATUSES,
    )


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
            status="Applied",
        )

        db.session.add(application)
        db.session.flush()

        db.session.add(
            ApplicationStatusHistory(
                application_id=application.id,
                old_status=None,
                new_status=application.status,
            )
        )

        db.session.commit()
        flash("Job application added.", "success")

        return redirect(
            url_for("applications.view_application", application_id=application.id)
        )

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
    status_form = StatusUpdateForm(status=application.status)

    return render_template(
        "applications/detail.html",
        application=application,
        note_form=note_form,
        status_form=status_form,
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

    return redirect(
        url_for("applications.view_application", application_id=application.id)
    )


@applications_bp.route(
    "/<int:application_id>/notes/<int:note_id>/edit",
    methods=["GET", "POST"],
)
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
        return redirect(
            url_for("applications.view_application", application_id=application.id)
        )

    return render_template(
        "applications/edit_note.html",
        application=application,
        note=note,
        form=form,
    )


@applications_bp.route(
    "/<int:application_id>/notes/<int:note_id>/delete",
    methods=["POST"],
)
@login_required
def delete_note(application_id: int, note_id: int):
    """Delete a note from a job application."""
    application = _get_owned_application_or_404(application_id)
    note = _get_owned_note_or_404(application, note_id)

    db.session.delete(note)
    db.session.commit()
    flash("Note deleted.", "info")

    return redirect(
        url_for("applications.view_application", application_id=application.id)
    )


@applications_bp.route("/<int:application_id>/status", methods=["POST"])
@login_required
def update_status(application_id: int):
    """Update application status and record its history."""
    application = _get_owned_application_or_404(application_id)
    form = StatusUpdateForm()

    if form.validate_on_submit():
        new_status = form.status.data

        if new_status != application.status:
            old_status = application.status
            application.status = new_status

            db.session.add(
                ApplicationStatusHistory(
                    application_id=application.id,
                    old_status=old_status,
                    new_status=new_status,
                )
            )

            db.session.commit()
            flash(f"Status updated to {new_status}.", "success")
        else:
            flash("Status is already set to that value.", "info")
    else:
        flash("Invalid status selection.", "danger")

    return redirect(
        url_for("applications.view_application", application_id=application.id)
    )


@applications_bp.route("/<int:application_id>/edit", methods=["GET", "POST"])
@login_required
def edit_application(application_id: int):
    """Edit an existing job application."""
    application = _get_owned_application_or_404(application_id)
    form = JobApplicationForm(obj=application)

    if form.validate_on_submit():
        application.company_name = form.company_name.data.strip()
        application.job_title = form.job_title.data.strip()
        application.location = (
            form.location.data.strip() if form.location.data else None
        )
        application.salary = (
            form.salary.data.strip() if form.salary.data else None
        )
        application.job_url = (
            form.job_url.data.strip() if form.job_url.data else None
        )
        application.application_date = form.application_date.data

        db.session.commit()
        flash("Job application updated.", "success")

        return redirect(
            url_for("applications.view_application", application_id=application.id)
        )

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
