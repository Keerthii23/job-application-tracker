from flask_login import current_user
from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, ValidationError

from app.models.user import User


class ProfileForm(FlaskForm):
    """Form for updating the authenticated user's profile."""

    name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = EmailField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    submit = SubmitField("Save Changes")

    def validate_email(self, field) -> None:
        """Reject duplicate emails belonging to other users."""
        normalized_email = field.data.strip().lower()
        existing = User.query.filter_by(email=normalized_email).first()
        if existing is not None and existing.id != current_user.id:
            raise ValidationError("An account with this email already exists.")
