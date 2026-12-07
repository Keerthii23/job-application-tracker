from flask_login import UserMixin

from app import db


class User(UserMixin, db.Model):
    """Minimal user model for Flask-Login foundation."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)

    def __repr__(self) -> str:
        return f"<User {self.email}>"
