import re
from datetime import date

from app import db
from app.models.deadline import FollowUpDeadline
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


def test_create_toggle_delete_deadline(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        job_app = JobApplication(
            user_id=uid,
            company_name="Acme",
            job_title="Engineer",
            application_date=date(2026, 12, 7),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    token = _extract_csrf_token(client.get("/deadlines/new"))
    resp = client.post(
        "/deadlines/new",
        data={
            "csrf_token": token,
            "application_id": str(app_id),
            "due_date": "2026-12-14",
            "description": "Follow up with hiring manager",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Follow-up deadline added." in resp.data

    with app.app_context():
        dl_id = FollowUpDeadline.query.filter_by(user_id=uid).first().id

    toggle_token = _extract_csrf_token(client.get("/deadlines/"))
    client.post(
        f"/deadlines/{dl_id}/toggle",
        data={"csrf_token": toggle_token},
        follow_redirects=True,
    )
    with app.app_context():
        assert db.session.get(FollowUpDeadline, dl_id).is_done is True

    del_token = _extract_csrf_token(client.get("/deadlines/"))
    client.post(
        f"/deadlines/{dl_id}/delete",
        data={"csrf_token": del_token},
        follow_redirects=True,
    )
    with app.app_context():
        assert db.session.get(FollowUpDeadline, dl_id) is None
