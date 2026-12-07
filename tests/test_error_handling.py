from flask import abort


def test_custom_403_page(app):
    @app.route("/trigger-403")
    def trigger_403():
        abort(403)

    client = app.test_client()
    resp = client.get("/trigger-403")
    assert resp.status_code == 403
    assert b"403" in resp.data
    assert b"You do not have permission" in resp.data
