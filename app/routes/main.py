from flask import Blueprint, jsonify, render_template
from flask_login import current_user, login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render the application homepage."""
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    """Render the authenticated user's dashboard."""
    return render_template("dashboard.html", user=current_user)


@main_bp.route("/health")
def health_check():
    """Return application health status."""
    return jsonify({"status": "ok"}), 200
