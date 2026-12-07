from flask_wtf import FlaskForm
from wtforms import EmailField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class ContactForm(FlaskForm):
    """Form for creating and editing a company or recruiter contact."""

    name = StringField(
        "Contact Name",
        validators=[DataRequired(), Length(min=1, max=150)],
    )
    company_name = StringField(
        "Company Name",
        validators=[DataRequired(), Length(min=1, max=150)],
    )
    email = EmailField(
        "Email Address",
        validators=[Optional(), Email(), Length(max=255)],
    )
    phone = StringField(
        "Phone",
        validators=[Optional(), Length(max=50)],
    )
    application_id = SelectField(
        "Related Application",
        coerce=int,
        validators=[Optional()],
    )
    notes = TextAreaField(
        "Notes",
        validators=[Optional(), Length(max=1000)],
    )
    submit = SubmitField("Save Contact")
