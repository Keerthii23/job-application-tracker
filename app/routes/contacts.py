from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms.contact import ContactForm
from app.models.contact import Contact
from app.models.job_application import JobApplication

contacts_bp = Blueprint("contacts", __name__, url_prefix="/contacts")


def _get_owned_contact_or_404(contact_id: int) -> Contact:
    contact = db.session.get(Contact, contact_id)
    if contact is None:
        abort(404)
    if contact.user_id != current_user.id:
        abort(403)
    return contact


def _populate_application_choices(form: ContactForm) -> None:
    apps = (
        JobApplication.query.filter_by(user_id=current_user.id)
        .order_by(JobApplication.company_name.asc())
        .all()
    )
    form.application_id.choices = [(0, "— None —")] + [
        (a.id, f"{a.company_name} - {a.job_title}") for a in apps
    ]


@contacts_bp.route("/")
@login_required
def list_contacts():
    """List contacts owned by the current user."""
    contacts = (
        Contact.query.filter_by(user_id=current_user.id)
        .order_by(Contact.company_name.asc(), Contact.name.asc())
        .all()
    )
    return render_template("contacts/list.html", contacts=contacts)


@contacts_bp.route("/new", methods=["GET", "POST"])
@login_required
def create_contact():
    """Create a new company or recruiter contact."""
    form = ContactForm()
    _populate_application_choices(form)

    if form.validate_on_submit():
        selected_app_id = form.application_id.data if form.application_id.data else None
        if selected_app_id:
            app_obj = db.session.get(JobApplication, selected_app_id)
            if app_obj is None or app_obj.user_id != current_user.id:
                abort(403)

        contact = Contact(
            user_id=current_user.id,
            application_id=selected_app_id,
            name=form.name.data.strip(),
            company_name=form.company_name.data.strip(),
            email=form.email.data.strip().lower() if form.email.data else None,
            phone=form.phone.data.strip() if form.phone.data else None,
            notes=form.notes.data.strip() if form.notes.data else None,
        )
        db.session.add(contact)
        db.session.commit()
        flash("Contact added.", "success")
        return redirect(url_for("contacts.list_contacts"))

    return render_template("contacts/form.html", form=form, title="Add Contact")


@contacts_bp.route("/<int:contact_id>/edit", methods=["GET", "POST"])
@login_required
def edit_contact(contact_id: int):
    """Edit an existing contact."""
    contact = _get_owned_contact_or_404(contact_id)
    form = ContactForm(obj=contact)
    _populate_application_choices(form)
    if not form.is_submitted():
        form.application_id.data = contact.application_id or 0

    if form.validate_on_submit():
        selected_app_id = form.application_id.data if form.application_id.data else None
        if selected_app_id:
            app_obj = db.session.get(JobApplication, selected_app_id)
            if app_obj is None or app_obj.user_id != current_user.id:
                abort(403)

        contact.name = form.name.data.strip()
        contact.company_name = form.company_name.data.strip()
        contact.email = form.email.data.strip().lower() if form.email.data else None
        contact.phone = form.phone.data.strip() if form.phone.data else None
        contact.application_id = selected_app_id
        contact.notes = form.notes.data.strip() if form.notes.data else None
        db.session.commit()
        flash("Contact updated.", "success")
        return redirect(url_for("contacts.list_contacts"))

    return render_template("contacts/form.html", form=form, title="Edit Contact")


@contacts_bp.route("/<int:contact_id>/delete", methods=["POST"])
@login_required
def delete_contact(contact_id: int):
    """Delete a contact."""
    contact = _get_owned_contact_or_404(contact_id)
    db.session.delete(contact)
    db.session.commit()
    flash("Contact deleted.", "info")
    return redirect(url_for("contacts.list_contacts"))
