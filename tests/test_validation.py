import re
from datetime import date, timedelta

from app import db
from app.models.user import User


def _extract_csrf_token(response) -> str:
    match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', response.data)
    assert match is not None
    return match.group(1).decode("utf-8")


def _create_and_login(app, client, email="alice@example.com", password="Password123"):
    with app.app_context():
        user = User(name="Alice", email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

    token = _extract_csrf_token(client.get("/login"))
    client.post(
        "/login",
        data={"csrf_token": token, "email": email, "password": password},
        follow_redirects=True,
    )


def test_rejects_whitespace_only_company_and_future_date(app, client):
    _create_and_login(app, client)
    token = _extract_csrf_token(client.get("/applications/new"))
    future = (date.today() + timedelta(days=5)).isoformat()

    resp = client.post(
        "/applications/new",
        data={
            "csrf_token": token,
            "company_name": "   ",
            "job_title": "Engineer",
            "job_url": "ftp://invalid.example.com/job",
            "application_date": future,
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"cannot be blank or whitespace only" in resp.data
    assert b"Application date cannot be in the future." in resp.data
    assert b"URL must start with http:// or https://." in resp.data
