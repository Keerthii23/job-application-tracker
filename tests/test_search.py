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


def test_search_by_company_and_title(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        db.session.add_all(
            [
                JobApplication(
                    user_id=uid,
                    company_name="Google",
                    job_title="Backend Engineer",
                    application_date=date(2026, 12, 1),
                ),
                JobApplication(
                    user_id=uid,
                    company_name="Stripe",
                    job_title="Frontend Developer",
                    application_date=date(2026, 12, 2),
                ),
            ]
        )
        db.session.commit()

    resp_company = client.get("/applications/?q=google")
    assert resp_company.status_code == 200
    assert b"Google" in resp_company.data
    assert b"Stripe" not in resp_company.data

    resp_title = client.get("/applications/?q=Frontend")
    assert resp_title.status_code == 200
    assert b"Stripe" in resp_title.data
    assert b"Google" not in resp_title.data


def test_search_validation_truncates_long_query(app, client):
    _create_and_login(app, client)
    long_q = "a" * 120
    resp = client.get(f"/applications/?q={long_q}")
    assert resp.status_code == 200
    assert b"Search query is too long" in resp.data
