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


def test_filter_by_status_company_and_date_range(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        db.session.add_all(
            [
                JobApplication(
                    user_id=uid,
                    company_name="Acme",
                    job_title="Backend",
                    status="Applied",
                    application_date=date(2026, 12, 1),
                ),
                JobApplication(
                    user_id=uid,
                    company_name="Beta",
                    job_title="Frontend",
                    status="Interview",
                    application_date=date(2026, 12, 10),
                ),
            ]
        )
        db.session.commit()

    resp_status = client.get("/applications/?status=Interview")
    assert resp_status.status_code == 200
    assert b"Beta" in resp_status.data
    assert b"Acme" not in resp_status.data

    resp_company = client.get("/applications/?company=Acme")
    assert b"Acme" in resp_company.data
    assert b"Beta" not in resp_company.data

    resp_date = client.get("/applications/?date_from=2026-12-05&date_to=2026-12-15")
    assert b"Beta" in resp_date.data
    assert b"Acme" not in resp_date.data
