import re
from datetime import date

from app import db
from app.models.job_application import JobApplication
from app.models.status_history import ApplicationStatusHistory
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


def test_new_application_defaults_to_applied_and_records_history(app, client):
    _create_and_login(app, client)
    token = _extract_csrf_token(client.get("/applications/new"))

    resp = client.post(
        "/applications/new",
        data={
            "csrf_token": token,
            "company_name": "Acme",
            "job_title": "Engineer",
            "application_date": "2026-12-07",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Applied" in resp.data

    with app.app_context():
        job_app = JobApplication.query.first()
        assert job_app.status == "Applied"
        assert len(job_app.status_history) == 1
        assert job_app.status_history[0].old_status is None
        assert job_app.status_history[0].new_status == "Applied"


def test_update_status_records_history(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        job_app = JobApplication(
            user_id=uid,
            company_name="Beta",
            job_title="Dev",
            application_date=date(2026, 12, 7),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    token = _extract_csrf_token(client.get(f"/applications/{app_id}"))
    resp = client.post(
        f"/applications/{app_id}/status",
        data={"csrf_token": token, "status": "Interview"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Status updated to Interview." in resp.data

    with app.app_context():
        updated = db.session.get(JobApplication, app_id)
        assert updated.status == "Interview"
        history = ApplicationStatusHistory.query.filter_by(application_id=app_id).all()
        assert len(history) == 1
        assert history[0].old_status == "Applied"
        assert history[0].new_status == "Interview"


def test_update_status_enforces_ownership(app, client):
    with app.app_context():
        owner = User(name="Owner", email="owner@example.com")
        owner.set_password("Password123")
        db.session.add(owner)
        db.session.commit()

        job_app = JobApplication(
            user_id=owner.id,
            company_name="Secret",
            job_title="Lead",
            application_date=date(2026, 12, 7),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    _create_and_login(app, client, email="other@example.com")
    token = _extract_csrf_token(client.get("/applications/"))
    resp = client.post(
        f"/applications/{app_id}/status",
        data={"csrf_token": token, "status": "Offer"},
    )
    assert resp.status_code == 403
