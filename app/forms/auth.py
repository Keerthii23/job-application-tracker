from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from app.models.user import User


class RegistrationForm(FlaskForm):
    """Form for new user registration."""

    name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = EmailField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=255)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8, max=128)],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Register")

    def validate_email(self, field) -> None:
        """Reject duplicate email addresses."""
        normalized_email = field.data.strip().lower()
        if User.query.filter_by(email=normalized_email).first() is not None:
            raise ValidationError("An account with this email already exists.")


class LoginForm(FlaskForm):
    """Form for user login."""

    email = EmailField(
        "Email Address",
        validators=[DataRequired(), Email()],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired()],
    )
    submit = SubmitField("Log In")
