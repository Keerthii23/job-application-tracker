from flask_wtf import FlaskForm
from wtforms import SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length


class ApplicationNoteForm(FlaskForm):
    """Form for adding or editing a note on a job application."""

    content = TextAreaField(
        "Note",
        validators=[DataRequired(), Length(min=1, max=2000)],
    )
    submit = SubmitField("Save Note")
