from flask import Blueprint, jsonify, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render the application homepage."""
    return render_template("index.html")


@main_bp.route("/health")
def health_check():
    """Return application health status."""
    return jsonify({"status": "ok"}), 200
