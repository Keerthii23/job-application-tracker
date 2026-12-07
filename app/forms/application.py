from datetime import date

from flask_wtf import FlaskForm
from wtforms import DateField, StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, URL, ValidationError


def _strip_required(form, field) -> None:
    if field.data is None or not field.data.strip():
        raise ValidationError("This field cannot be blank or whitespace only.")


class JobApplicationForm(FlaskForm):
    """Form for creating and editing a job application."""

    company_name = StringField(
        "Company Name",
        validators=[DataRequired(), _strip_required, Length(min=1, max=150)],
    )
    job_title = StringField(
        "Job Title",
        validators=[DataRequired(), _strip_required, Length(min=1, max=150)],
    )
    location = StringField(
        "Location",
        validators=[Optional(), Length(max=150)],
    )
    salary = StringField(
        "Salary / Compensation",
        validators=[Optional(), Length(max=100)],
    )
    job_url = URLField(
        "Job Posting URL",
        validators=[Optional(), URL(message="Please enter a valid URL."), Length(max=500)],
    )
    application_date = DateField(
        "Application Date",
        default=date.today,
        validators=[DataRequired()],
    )
    submit = SubmitField("Save Application")

    def validate_job_url(self, field) -> None:
        if field.data and not field.data.strip().startswith(("http://", "https://")):
            raise ValidationError("URL must start with http:// or https://.")

    def validate_application_date(self, field) -> None:
        if field.data and field.data > date.today():
            raise ValidationError("Application date cannot be in the future.")
