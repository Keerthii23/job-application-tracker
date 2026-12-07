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


def test_reports_page_and_json_data(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        db.session.add(
            JobApplication(
                user_id=uid,
                company_name="Acme",
                job_title="Dev",
                status="Interview",
                application_date=date(2026, 12, 7),
            )
        )
        db.session.commit()

    page_resp = client.get("/reports")
    assert page_resp.status_code == 200
    assert b"Visual Reports" in page_resp.data

    data_resp = client.get("/reports/data")
    assert data_resp.status_code == 200
    payload = data_resp.get_json()
    assert "labels" in payload
    assert "counts" in payload
    idx = payload["labels"].index("Interview")
    assert payload["counts"][idx] == 1
