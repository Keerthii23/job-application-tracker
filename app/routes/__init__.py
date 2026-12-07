from app.routes.applications import applications_bp
from app.routes.auth import auth_bp
from app.routes.deadlines import deadlines_bp
from app.routes.main import main_bp

__all__ = ["applications_bp", "auth_bp", "deadlines_bp", "main_bp"]
