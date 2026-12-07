import re

from app import db
from app.models.activity import ActivityLog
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
        uid = user.id

    token = _extract_csrf_token(client.get("/login"))
    client.post(
        "/login",
        data={"csrf_token": token, "email": email, "password": password},
        follow_redirects=True,
    )
    return uid


def test_activity_log_records_create_and_renders_feed(app, client):
    uid = _create_and_login(app, client)
    token = _extract_csrf_token(client.get("/applications/new"))
    client.post(
        "/applications/new",
        data={
            "csrf_token": token,
            "company_name": "Acme",
            "job_title": "Engineer",
            "application_date": "2026-12-07",
        },
        follow_redirects=True,
    )

    resp = client.get("/activity/")
    assert resp.status_code == 200
    assert b"CREATED" in resp.data
    assert b"Added Acme - Engineer" in resp.data

    with app.app_context():
        assert ActivityLog.query.filter_by(user_id=uid).count() == 1
