import re
from datetime import date

from app import db
from app.models.job_application import JobApplication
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


def test_csv_export_requires_auth(client):
    resp = client.get("/applications/export", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_csv_export_returns_only_owned_records(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        other = User(name="Other", email="other@example.com")
        other.set_password("Password123")
        db.session.add(other)
        db.session.flush()

        db.session.add_all(
            [
                JobApplication(
                    user_id=uid,
                    company_name="Acme",
                    job_title="Engineer",
                    location="Remote",
                    application_date=date(2026, 12, 7),
                ),
                JobApplication(
                    user_id=other.id,
                    company_name="SecretCorp",
                    job_title="Director",
                    application_date=date(2026, 12, 7),
                ),
            ]
        )
        db.session.commit()

    resp = client.get("/applications/export")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["Content-Type"]
    assert "job_applications.csv" in resp.headers["Content-Disposition"]
    assert b"Acme,Engineer,Remote" in resp.data
    assert b"SecretCorp" not in resp.data
