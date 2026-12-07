import re

from app import db
from app.models.reminder import Reminder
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


def test_create_toggle_delete_reminder(app, client):
    uid = _create_and_login(app, client)
    token = _extract_csrf_token(client.get("/reminders/new"))

    resp = client.post(
        "/reminders/new",
        data={
            "csrf_token": token,
            "title": "Follow up with Acme",
            "remind_at": "2026-12-12T09:00",
            "application_id": "0",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Reminder created." in resp.data
    assert b"Follow up with Acme" in resp.data

    with app.app_context():
        rem_id = Reminder.query.filter_by(user_id=uid).first().id

    toggle_token = _extract_csrf_token(client.get("/reminders/"))
    client.post(
        f"/reminders/{rem_id}/toggle",
        data={"csrf_token": toggle_token},
        follow_redirects=True,
    )
    with app.app_context():
        assert db.session.get(Reminder, rem_id).is_completed is True

    del_token = _extract_csrf_token(client.get("/reminders/"))
    client.post(
        f"/reminders/{rem_id}/delete",
        data={"csrf_token": del_token},
        follow_redirects=True,
    )
    with app.app_context():
        assert db.session.get(Reminder, rem_id) is None
