from flask_wtf import FlaskForm
from wtforms import DateTimeLocalField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.models.interview import INTERVIEW_TYPES


class InterviewForm(FlaskForm):
    """Form for scheduling an interview."""

    application_id = SelectField(
        "Job Application",
        coerce=int,
        validators=[DataRequired()],
    )
    scheduled_at = DateTimeLocalField(
        "Date & Time",
        format="%Y-%m-%dT%H:%M",
        validators=[DataRequired()],
    )
    interview_type = SelectField(
        "Interview Type",
        choices=[(t, t) for t in INTERVIEW_TYPES],
        validators=[DataRequired()],
    )
    location_or_link = StringField(
        "Location or Meeting Link",
        validators=[Optional(), Length(max=300)],
    )
    notes = TextAreaField(
        "Preparation Notes",
        validators=[Optional(), Length(max=1000)],
    )
    submit = SubmitField("Schedule Interview")
