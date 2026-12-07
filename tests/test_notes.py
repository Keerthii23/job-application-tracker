import re
from datetime import date

from app import db
from app.models.job_application import JobApplication
from app.models.note import ApplicationNote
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


def test_add_edit_delete_note(app, client):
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

    token = _extract_csrf_token(client.get(f"/applications/{app_id}"))
    add_resp = client.post(
        f"/applications/{app_id}/notes",
        data={"csrf_token": token, "content": "Prepared system design notes."},
        follow_redirects=True,
    )
    assert add_resp.status_code == 200
    assert b"Note added." in add_resp.data
    assert b"Prepared system design notes." in add_resp.data

    with app.app_context():
        note_id = ApplicationNote.query.first().id

    edit_token = _extract_csrf_token(client.get(f"/applications/{app_id}/notes/{note_id}/edit"))
    edit_resp = client.post(
        f"/applications/{app_id}/notes/{note_id}/edit",
        data={"csrf_token": edit_token, "content": "Updated prep notes."},
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    assert b"Note updated." in edit_resp.data
    assert b"Updated prep notes." in edit_resp.data

    del_token = _extract_csrf_token(client.get(f"/applications/{app_id}"))
    del_resp = client.post(
        f"/applications/{app_id}/notes/{note_id}/delete",
        data={"csrf_token": del_token},
        follow_redirects=True,
    )
    assert del_resp.status_code == 200
    assert b"Note deleted." in del_resp.data


def test_note_ownership_enforced(app, client):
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
        db.session.flush()
        note = ApplicationNote(
            application_id=job_app.id,
            user_id=owner.id,
            content="Private note",
        )
        db.session.add(note)
        db.session.commit()
        app_id, note_id = job_app.id, note.id

    _create_and_login(app, client, email="other@example.com")
    assert client.get(f"/applications/{app_id}/notes/{note_id}/edit").status_code == 403
