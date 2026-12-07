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


def test_dashboard_displays_stats_and_recent_applications(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        db.session.add_all(
            [
                JobApplication(
                    user_id=uid,
                    company_name="Acme",
                    job_title="Backend Dev",
                    status="Applied",
                    application_date=date(2026, 12, 1),
                ),
                JobApplication(
                    user_id=uid,
                    company_name="Beta",
                    job_title="Staff Eng",
                    status="Interview",
                    application_date=date(2026, 12, 5),
                ),
            ]
        )
        db.session.commit()

    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"Recent Applications" in resp.data
    assert b"Acme" in resp.data
    assert b"Beta" in resp.data
