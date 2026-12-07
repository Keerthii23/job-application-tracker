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


def _create_and_login_user(
    app,
    client,
    name="Alice Smith",
    email="alice@example.com",
    password="Password123",
):
    """Create a user in the database and log them in."""
    with app.app_context():
        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        user_id = user.id

    login_get = client.get("/login")
    token = _extract_csrf_token(login_get)
    client.post(
        "/login",
        data={"csrf_token": token, "email": email, "password": password},
        follow_redirects=True,
    )
    return user_id


def test_profile_requires_authentication(client):
    """Unauthenticated requests to /profile redirect to /login."""
    response = client.get("/profile", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_profile_view_displays_current_user(app, client):
    """Authenticated user sees their name and email on /profile."""
    _create_and_login_user(app, client, name="Alice Smith", email="alice@example.com")

    response = client.get("/profile")
    assert response.status_code == 200
    assert b"Alice Smith" in response.data
    assert b"alice@example.com" in response.data


def test_profile_update_name_and_email(app, client):
    """Authenticated user can update their own name and email."""
    user_id = _create_and_login_user(app, client)

    get_resp = client.get("/profile")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        "/profile",
        data={
            "csrf_token": token,
            "name": "Alice Updated",
            "email": "alice.updated@example.com",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Your profile has been updated." in post_resp.data

    with app.app_context():
        user = db.session.get(User, user_id)
        assert user.name == "Alice Updated"
        assert user.email == "alice.updated@example.com"


def test_profile_update_allows_keeping_own_email(app, client):
    """Updating name while keeping the same email succeeds."""
    user_id = _create_and_login_user(app, client, name="Alice", email="alice@example.com")

    get_resp = client.get("/profile")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        "/profile",
        data={
            "csrf_token": token,
            "name": "Alice Renamed",
            "email": "alice@example.com",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Your profile has been updated." in post_resp.data

    with app.app_context():
        user = db.session.get(User, user_id)
        assert user.name == "Alice Renamed"


def test_profile_rejects_duplicate_email_from_other_user(app, client):
    """Updating email to one already used by another user is rejected."""
    with app.app_context():
        other = User(name="Bob", email="bob@example.com")
        other.set_password("Password123")
        db.session.add(other)
        db.session.commit()

    user_id = _create_and_login_user(app, client, name="Alice", email="alice@example.com")

    get_resp = client.get("/profile")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        "/profile",
        data={
            "csrf_token": token,
            "name": "Alice",
            "email": "bob@example.com",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"An account with this email already exists." in post_resp.data

    with app.app_context():
        user = db.session.get(User, user_id)
        assert user.email == "alice@example.com"


def test_profile_validation_rejects_invalid_email_and_empty_name(app, client):
    """Profile form rejects empty name and invalid email format."""
    _create_and_login_user(app, client)

    get_resp = client.get("/profile")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        "/profile",
        data={
            "csrf_token": token,
            "name": "",
            "email": "not-an-email",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"This field is required." in post_resp.data
    assert b"Invalid email address." in post_resp.data
