import re
from datetime import date

from app import db
from app.models.contact import Contact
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


def test_create_edit_delete_contact_with_application(app, client):
    uid = _create_and_login(app, client)
    with app.app_context():
        job_app = JobApplication(
            user_id=uid,
            company_name="Acme",
            job_title="Backend Dev",
            application_date=date(2026, 12, 7),
        )
        db.session.add(job_app)
        db.session.commit()
        app_id = job_app.id

    token = _extract_csrf_token(client.get("/contacts/new"))
    resp = client.post(
        "/contacts/new",
        data={
            "csrf_token": token,
            "name": "Jane Recruiter",
            "company_name": "Acme",
            "email": "jane@acme.com",
            "phone": "555-0100",
            "application_id": str(app_id),
            "notes": "Initial phone screen contact",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Contact added." in resp.data
    assert b"Jane Recruiter" in resp.data

    with app.app_context():
        cid = Contact.query.first().id

    edit_token = _extract_csrf_token(client.get(f"/contacts/{cid}/edit"))
    edit_resp = client.post(
        f"/contacts/{cid}/edit",
        data={
            "csrf_token": edit_token,
            "name": "Jane Updated",
            "company_name": "Acme",
            "email": "jane@acme.com",
            "phone": "555-0199",
            "application_id": "0",
            "notes": "Updated notes",
        },
        follow_redirects=True,
    )
    assert edit_resp.status_code == 200
    assert b"Contact updated." in edit_resp.data
    assert b"Jane Updated" in edit_resp.data

    del_token = _extract_csrf_token(client.get("/contacts/"))
    del_resp = client.post(
        f"/contacts/{cid}/delete",
        data={"csrf_token": del_token},
        follow_redirects=True,
    )
    assert del_resp.status_code == 200
    assert b"Contact deleted." in del_resp.data


def test_contact_ownership_enforced(app, client):
    with app.app_context():
        owner = User(name="Owner", email="owner@example.com")
        owner.set_password("Password123")
        db.session.add(owner)
        db.session.flush()
        contact = Contact(user_id=owner.id, name="Recruiter", company_name="Secret")
        db.session.add(contact)
        db.session.commit()
        cid = contact.id

    _create_and_login(app, client, email="other@example.com")
    assert client.get(f"/contacts/{cid}/edit").status_code == 403
