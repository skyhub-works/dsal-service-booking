import models


def test_super_accounts_list_has_seeds(client, login):
    login(client, "superadmin")
    resp = client.get("/admin/accounts")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    for name in ("superadmin", "admin_job", "admin_train", "admin_tour", "admin_community"):
        assert name in html


def test_super_create_account_scoped_login(client, login):
    login(client, "superadmin")
    resp = client.post("/admin/accounts/new", data={
        "username": "newadmin", "password": "pw12345", "school": "職業培訓中心"})
    assert resp.status_code == 302
    client.post("/admin/logout")
    login(client, "newadmin", "pw12345")
    html = client.get("/admin/").get_data(as_text=True)
    assert "服務設計思維培訓" in html
    assert "AI 與公共服務應用講座" not in html


def test_duplicate_username_rejected(client, login):
    login(client, "superadmin")
    before = len(models.list_admins())
    resp = client.post("/admin/accounts/new", data={
        "username": "admin_job", "password": "x", "school": "職業培訓中心"},
        follow_redirects=True)
    assert "用戶名已存在" in resp.get_data(as_text=True)
    assert len(models.list_admins()) == before


def test_disable_via_edit_invalidates_existing_session(client, login):
    import app as app_module
    other = app_module.app.test_client()
    login(other, "admin_job")
    assert other.get("/admin/").status_code == 200
    login(client, "superadmin")
    job_id = models.get_admin_by_username("admin_job")[0]
    resp = client.post(f"/admin/accounts/{job_id}/edit",
                       data={"school": models.SCHOOLS[0], "is_active": "0"})
    assert resp.status_code == 302
    assert other.get("/admin/").status_code == 302
    resp = login(other, "admin_job")
    assert "用戶名或密碼錯誤" in resp.get_data(as_text=True)


def test_rebind_school_changes_scope(client, login):
    login(client, "superadmin")
    train_id = models.get_admin_by_username("admin_train")[0]
    client.post(f"/admin/accounts/{train_id}/edit",
                data={"school": "社區服務中心", "is_active": "1"})
    client.post("/admin/logout")
    login(client, "admin_train")
    html = client.get("/admin/").get_data(as_text=True)
    assert "社區文藝匯演" in html
    assert "服務設計思維培訓" not in html


def test_normal_accounts_forbidden(client, login):
    login(client, "admin_community")
    aid = models.get_admin_by_username("admin_job")[0]
    assert client.get("/admin/accounts").status_code == 403
    assert client.get("/admin/accounts/new").status_code == 403
    assert client.post("/admin/accounts/new", data={
        "username": "x", "password": "y", "school": models.SCHOOLS[0]}).status_code == 403
    assert client.get(f"/admin/accounts/{aid}/edit").status_code == 403
    assert client.post(f"/admin/accounts/{aid}/edit", data={
        "school": models.SCHOOLS[0], "is_active": "1"}).status_code == 403


def test_nav_role_aware(client, login):
    login(client, "superadmin")
    html = client.get("/admin/").get_data(as_text=True)
    assert "賬號管理" in html
    assert "/admin/logout" in html
    assert "superadmin" in html
    client.post("/admin/logout")
    login(client, "admin_community")
    html = client.get("/admin/").get_data(as_text=True)
    assert "賬號管理" not in html
    assert "/admin/logout" in html
    assert "admin_community" in html


def test_super_cannot_disable_super_account(client, login):
    login(client, "superadmin")
    super_id = models.get_admin_by_username("superadmin")[0]
    resp = client.post(f"/admin/accounts/{super_id}/edit",
                       data={"is_active": "0"}, follow_redirects=True)
    assert "不可停用超級管理員賬號" in resp.get_data(as_text=True)
    assert models.get_admin(super_id)[5] == 1
    assert client.get("/admin/").status_code == 200