from datetime import date

from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length


class FollowUpDeadlineForm(FlaskForm):
    """Form for creating a follow-up deadline."""

    application_id = SelectField(
        "Job Application",
        coerce=int,
        validators=[DataRequired()],
    )
    due_date = DateField(
        "Due Date",
        default=date.today,
        validators=[DataRequired()],
    )
    description = StringField(
        "Follow-up Action",
        validators=[DataRequired(), Length(min=1, max=250)],
    )
    submit = SubmitField("Save Deadline")
