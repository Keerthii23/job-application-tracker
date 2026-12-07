import io
import re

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


def test_csv_import_creates_applications_and_skips_invalid_rows(app, client):
    uid = _create_and_login(app, client)
    token = _extract_csrf_token(client.get("/applications/import"))

    csv_content = (
        "Company Name,Job Title,Location,Salary,Job URL,Application Date\n"
        "Acme,Engineer,Remote,$120k,https://acme.example.com,2026-12-07\n"
        ",Missing Company,Remote,,,2026-12-07\n"
        "BadDateCo,Dev,NYC,,,not-a-date\n"
    )
    resp = client.post(
        "/applications/import",
        data={
            "csrf_token": token,
            "file": (io.BytesIO(csv_content.encode("utf-8")), "apps.csv"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Imported 1 application(s). Skipped 2 invalid row(s)." in resp.data

    with app.app_context():
        apps = JobApplication.query.filter_by(user_id=uid).all()
        assert len(apps) == 1
        assert apps[0].company_name == "Acme"
