from datetime import date

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import DateField, StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, URL


class JobApplicationForm(FlaskForm):
    """Form for creating and editing a job application."""

    company_name = StringField(
        "Company Name",
        validators=[DataRequired(), Length(min=1, max=150)],
    )
    job_title = StringField(
        "Job Title",
        validators=[DataRequired(), Length(min=1, max=150)],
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


class CsvImportForm(FlaskForm):
    """Form for importing job applications from a CSV file."""

    file = FileField(
        "CSV File",
        validators=[
            FileRequired(),
            FileAllowed(["csv"], "Only .csv files are allowed."),
        ],
    )
    submit = SubmitField("Import CSV")
