import csv
import io

from flask import Blueprint, Response, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.application import JobApplicationForm
from app.models.job_application import JobApplication

applications_bp = Blueprint("applications", __name__, url_prefix="/applications")


def _get_owned_application_or_404(application_id: int) -> JobApplication:
    """Fetch a job application by ID and enforce user ownership."""
    application = db.session.get(JobApplication, application_id)
    if application is None:
        abort(404)
    if application.user_id != current_user.id:
        abort(403)
    return application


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


@applications_bp.route("/export")
@login_required
def export_applications():
    """Export the current user's job applications as a CSV download."""
    applications = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.application_date.desc(), JobApplication.id.desc())
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["Company Name", "Job Title", "Location", "Salary", "Job URL", "Application Date"]
    )
    for app_item in applications:
        writer.writerow(
            [
                app_item.company_name,
                app_item.job_title,
                app_item.location or "",
                app_item.salary or "",
                app_item.job_url or "",
                app_item.application_date.isoformat(),
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=job_applications.csv"},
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
    return render_template("applications/detail.html", application=application)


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
