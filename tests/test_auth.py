import re

from app import db
from app.models.user import User


def _extract_csrf_token(response) -> str:
    """Extract CSRF token from a rendered HTML form."""
    match = re.search(
        rb'name="csrf_token"[^>]*value="([^"]+)"',
        response.data,
    )
    assert match is not None, "CSRF token not found in response"
    return match.group(1).decode("utf-8")


def _register_user(client, name="Alice Smith", email="alice@example.com", password="Password123"):
    """Helper to register a user via the /register form."""
    get_resp = client.get("/register")
    token = _extract_csrf_token(get_resp)
    return client.post(
        "/register",
        data={
            "csrf_token": token,
            "name": name,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def _login_user(client, email="alice@example.com", password="Password123"):
    """Helper to log in a user via the /login form."""
    get_resp = client.get("/login")
    token = _extract_csrf_token(get_resp)
    return client.post(
        "/login",
        data={
            "csrf_token": token,
            "email": email,
            "password": password,
        },
        follow_redirects=True,
    )


def test_successful_registration(app, client):
    """A new user can register and their password is stored hashed."""
    response = _register_user(client)
    assert response.status_code == 200
    assert b"Registration successful. Please log in." in response.data

    with app.app_context():
        user = User.query.filter_by(email="alice@example.com").first()
        assert user is not None
        assert user.name == "Alice Smith"
        assert user.password_hash != "Password123"
        assert user.check_password("Password123") is True


def test_duplicate_email_rejection(app, client):
    """Registering with an already-used email is rejected."""
    _register_user(client, name="Alice", email="dup@example.com")
    response = _register_user(client, name="Bob", email="dup@example.com")

    assert response.status_code == 200
    assert b"An account with this email already exists." in response.data

    with app.app_context():
        assert User.query.filter_by(email="dup@example.com").count() == 1


def test_successful_login(client):
    """A registered user can log in with valid credentials."""
    _register_user(client)
    response = _login_user(client)
    assert response.status_code == 200
    assert b"Welcome, Alice Smith" in response.data


def test_invalid_password_rejection(client):
    """Logging in with an incorrect password is rejected with 401."""
    _register_user(client)
    response = _login_user(client, password="WrongPassword!")
    assert response.status_code == 401
    assert b"Invalid email or password." in response.data


def test_successful_logout(client):
    """A logged-in user can log out and is redirected to login."""
    _register_user(client)
    _login_user(client)

    dashboard_resp = client.get("/dashboard")
    token = _extract_csrf_token(dashboard_resp)
    logout_resp = client.post(
        "/logout",
        data={"csrf_token": token},
        follow_redirects=True,
    )
    assert logout_resp.status_code == 200
    assert b"You have been logged out." in logout_resp.data


def test_dashboard_access_when_logged_in(client):
    """Authenticated users can access their dashboard."""
    _register_user(client, name="Bob Jones", email="bob@example.com")
    _login_user(client, email="bob@example.com")

    response = client.get("/dashboard")
    assert response.status_code == 200
    assert b"Welcome, Bob Jones" in response.data
    assert b"bob@example.com" in response.data


def test_dashboard_redirects_when_unauthenticated(client):
    """Unauthenticated requests to /dashboard redirect to /login."""
    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
