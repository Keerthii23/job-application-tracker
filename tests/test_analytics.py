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


def test_analytics_computes_conversion_rates(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        db.session.add_all(
            [
                JobApplication(
                    user_id=uid,
                    company_name="A",
                    job_title="Dev",
                    status="Applied",
                    application_date=date(2026, 12, 1),
                ),
                JobApplication(
                    user_id=uid,
                    company_name="B",
                    job_title="Dev",
                    status="Offer",
                    application_date=date(2026, 12, 2),
                ),
            ]
        )
        db.session.commit()

    resp = client.get("/analytics")
    assert resp.status_code == 200
    assert b"Application Analytics" in resp.data
    assert b"50.0%" in resp.data
