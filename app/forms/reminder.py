from flask_wtf import FlaskForm
from wtforms import DateTimeLocalField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, Optional


class ReminderForm(FlaskForm):
    """Form for creating a reminder."""

    title = StringField(
        "Reminder",
        validators=[DataRequired(), Length(min=1, max=200)],
    )
    remind_at = DateTimeLocalField(
        "Remind At",
        format="%Y-%m-%dT%H:%M",
        validators=[DataRequired()],
    )
    application_id = SelectField(
        "Related Application",
        coerce=int,
        validators=[Optional()],
    )
    submit = SubmitField("Save Reminder")
