import models


def test_admin_requires_login(client):
    resp = client.get("/admin/")
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]


def test_unauthenticated_post_management_redirects(client):
    before = len(models.list_activities_admin())
    resp = client.post("/admin/services/new", data={"title": "x"})
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]
    assert len(models.list_activities_admin()) == before


def test_login_success_redirects_to_admin(client, login):
    resp = login(client, "superadmin")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/admin/")


def test_login_wrong_password_generic_error(client, login):
    resp = login(client, "superadmin", "wrong-pass")
    assert resp.status_code == 200
    assert "用戶名或密碼錯誤" in resp.get_data(as_text=True)


def test_login_unknown_username_same_error(client, login):
    resp = login(client, "ghost", "whatever")
    assert resp.status_code == 200
    assert "用戶名或密碼錯誤" in resp.get_data(as_text=True)


def test_login_disabled_account_rejected(client, login):
    row = models.get_admin_by_username("admin_job")
    models.update_admin(row[0], is_active=0)
    resp = login(client, "admin_job")
    assert resp.status_code == 200
    assert "用戶名或密碼錯誤" in resp.get_data(as_text=True)


def test_logout_invalidates_session(client, login):
    login(client, "superadmin")
    assert client.get("/admin/").status_code == 200
    resp = client.post("/admin/logout")
    assert resp.status_code == 302
    assert client.get("/admin/").status_code == 302


def test_disabled_account_session_invalidated(client, login):
    login(client, "admin_job")
    assert client.get("/admin/").status_code == 200
    row = models.get_admin_by_username("admin_job")
    models.update_admin(row[0], is_active=0)
    assert client.get("/admin/").status_code == 302


def test_frontend_has_admin_entry(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert 'href="/admin"' in resp.get_data(as_text=True)