import re
from datetime import date

from app import db
from app.models.job_application import JobApplication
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


def test_applications_require_authentication(client):
    """Unauthenticated requests to /applications/ redirect to /login."""
    response = client.get("/applications/", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_create_and_view_application(app, client):
    """Authenticated user can create and view a job application."""
    _create_and_login_user(app, client)

    get_resp = client.get("/applications/new")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        "/applications/new",
        data={
            "csrf_token": token,
            "company_name": "Acme Corp",
            "job_title": "Backend Engineer",
            "location": "Remote",
            "salary": "$130,000",
            "job_url": "https://acme.example.com/jobs/1",
            "application_date": "2026-12-07",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Job application added." in post_resp.data
    assert b"Acme Corp" in post_resp.data
    assert b"Backend Engineer" in post_resp.data

    list_resp = client.get("/applications/")
    assert list_resp.status_code == 200
    assert b"Acme Corp" in list_resp.data


def test_edit_application(app, client):
    """Authenticated user can edit their own job application."""
    user_id = _create_and_login_user(app, client)

    with app.app_context():
        job_app = JobApplication(
            user_id=user_id,
            company_name="Old Co",
            job_title="Junior Dev",
            application_date=date(2026, 12, 1),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    get_resp = client.get(f"/applications/{app_id}/edit")
    token = _extract_csrf_token(get_resp)

    post_resp = client.post(
        f"/applications/{app_id}/edit",
        data={
            "csrf_token": token,
            "company_name": "New Co",
            "job_title": "Senior Dev",
            "location": "Hybrid",
            "salary": "$150,000",
            "job_url": "",
            "application_date": "2026-12-05",
        },
        follow_redirects=True,
    )
    assert post_resp.status_code == 200
    assert b"Job application updated." in post_resp.data
    assert b"New Co" in post_resp.data
    assert b"Senior Dev" in post_resp.data


def test_delete_application(app, client):
    """Authenticated user can delete their own job application."""
    user_id = _create_and_login_user(app, client)

    with app.app_context():
        job_app = JobApplication(
            user_id=user_id,
            company_name="Delete Me Co",
            job_title="QA Engineer",
            application_date=date(2026, 12, 2),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    detail_resp = client.get(f"/applications/{app_id}")
    token = _extract_csrf_token(detail_resp)

    del_resp = client.post(
        f"/applications/{app_id}/delete",
        data={"csrf_token": token},
        follow_redirects=True,
    )
    assert del_resp.status_code == 200
    assert b"Job application deleted." in del_resp.data

    with app.app_context():
        assert db.session.get(JobApplication, app_id) is None


def test_ownership_enforcement_prevents_access_by_other_user(app, client):
    """User B cannot view, edit, or delete User A's job application."""
    with app.app_context():
        user_a = User(name="User A", email="usera@example.com")
        user_a.set_password("Password123")
        db.session.add(user_a)
        db.session.commit()

        job_app = JobApplication(
            user_id=user_a.id,
            company_name="Secret Corp",
            job_title="Staff Engineer",
            application_date=date(2026, 12, 3),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    _create_and_login_user(app, client, name="User B", email="userb@example.com")

    assert client.get(f"/applications/{app_id}").status_code == 403
    assert client.get(f"/applications/{app_id}/edit").status_code == 403
    assert client.post(f"/applications/{app_id}/delete").status_code in (400, 403)
