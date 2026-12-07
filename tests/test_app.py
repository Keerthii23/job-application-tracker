def test_app_factory_testing_config(app):
    """Application factory configures testing mode and in-memory SQLite."""
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"
    assert app.config["WTF_CSRF_ENABLED"] is True


def test_homepage_returns_200(client):
    """Homepage renders successfully with Bootstrap layout."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Job Application Tracker" in response.data


def test_health_check_returns_ok(client):
    """Health-check endpoint returns JSON status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_custom_404_page(client):
    """Unknown routes render the custom 404 error page."""
    response = client.get("/nonexistent-page")
    assert response.status_code == 404
    assert b"404" in response.data
    assert b"could not be found" in response.data


def test_custom_500_page(app):
    """Unhandled exceptions render the custom 500 error page."""
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.route("/trigger-500")
    def trigger_500():
        raise RuntimeError("Simulated server error")

    client = app.test_client()
    response = client.get("/trigger-500")
    assert response.status_code == 500
    assert b"500" in response.data
    assert b"unexpected internal error" in response.data
