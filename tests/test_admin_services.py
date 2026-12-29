import models


def _form(**over):
    data = {"title": "新服務", "school": "社區服務中心", "date": "2026-04-01",
            "category": "社區活動", "location": "活動室A"}
    data.update(over)
    return data


def _count_activities():
    return models._conn().execute("SELECT COUNT(*) FROM activities").fetchone()[0]


def test_services_requires_login(client):
    assert client.get("/admin/").status_code == 302


def test_super_sees_all_services_with_five_columns(client, login):
    login(client, "superadmin")
    resp = client.get("/admin/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    for header in ("服務名稱", "服務機構", "服務時間", "當前狀態", "創建時間"):
        assert header in html
    for row in models.SEED:  # 全部 9 筆種子
        assert row[1] in html


def test_normal_sees_only_own_school(client, login):
    login(client, "admin_community")
    resp = client.get("/admin/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    own = [r[1] for r in models.SEED if r[0] == "社區服務中心"]
    assert len(own) == 3
    for title in own:
        assert title in html
    assert "AI 與公共服務應用講座" not in html


def test_super_create_service_draft_hidden_from_frontend(client, login):
    login(client, "superadmin")
    resp = client.post("/admin/services/new", data=_form())
    assert resp.status_code == 302
    rows = models.list_activities_admin()
    new = next(r for r in rows if r[1] == "新服務")
    assert new[4] == "draft"
    assert "新服務" not in client.get("/").get_data(as_text=True)
    assert client.get(f"/activity/{new[0]}").status_code == 404


def test_create_missing_title_rejected(client, login):
    login(client, "superadmin")
    before = _count_activities()
    resp = client.post("/admin/services/new", data=_form(title=""))
    assert resp.status_code == 200
    assert "請填寫所有必填欄位" in resp.get_data(as_text=True)
    assert _count_activities() == before


def test_normal_create_other_school_forbidden(client, login):
    login(client, "admin_community")
    before = _count_activities()
    resp = client.post("/admin/services/new", data=_form(school="職業培訓中心"))
    assert resp.status_code == 403
    assert _count_activities() == before


def test_normal_edit_own_school_ok(client, login):
    login(client, "admin_community")
    aid = models._conn().execute(
        "SELECT id FROM activities WHERE title='社區文藝匯演'").fetchone()[0]
    resp = client.post(f"/admin/services/{aid}/edit", data=_form(title="社區文藝匯演（改）"))
    assert resp.status_code == 302
    assert models.get_activity_admin(aid)[2] == "社區文藝匯演（改）"


def test_normal_edit_other_school_forbidden(client, login):
    login(client, "admin_community")
    aid = models._conn().execute(
        "SELECT id FROM activities WHERE title='AI 與公共服務應用講座'").fetchone()[0]
    resp = client.post(f"/admin/services/{aid}/edit", data=_form(title="篡改"))
    assert resp.status_code == 403
    assert models.get_activity_admin(aid)[2] == "AI 與公共服務應用講座"


def test_normal_get_edit_other_school_forbidden(client, login):
    login(client, "admin_community")
    aid = models._conn().execute(
        "SELECT id FROM activities WHERE title='AI 與公共服務應用講座'").fetchone()[0]
    assert client.get(f"/admin/services/{aid}/edit").status_code == 403


def _new_service_id(client):
    client.post("/admin/services/new", data=_form())
    return next(r[0] for r in models.list_activities_admin() if r[1] == "新服務")


def test_publish_unpublish_lifecycle(client, login):
    login(client, "superadmin")
    aid = _new_service_id(client)
    assert client.post(f"/admin/services/{aid}/publish").status_code == 302
    assert models.get_activity_admin(aid)[7] == "published"
    assert "新服務" in client.get("/").get_data(as_text=True)
    assert client.get(f"/activity/{aid}").status_code == 200
    assert client.post(f"/admin/services/{aid}/unpublish").status_code == 302
    assert models.get_activity_admin(aid)[7] == "draft"
    assert client.get(f"/activity/{aid}").status_code == 404


def test_set_status_ended_hides_frontend(client, login):
    login(client, "superadmin")
    aid = models._conn().execute(
        "SELECT id FROM activities WHERE title='AI 與公共服務應用講座'").fetchone()[0]
    assert client.get(f"/activity/{aid}").status_code == 200
    resp = client.post(f"/admin/services/{aid}/status", data={"status": "ended"})
    assert resp.status_code == 302
    assert models.get_activity_admin(aid)[7] == "ended"
    assert client.get(f"/activity/{aid}").status_code == 404


def test_invalid_status_rejected(client, login):
    login(client, "superadmin")
    aid = _new_service_id(client)
    resp = client.post(f"/admin/services/{aid}/status", data={"status": "bogus"},
                       follow_redirects=True)
    assert "非法狀態" in resp.get_data(as_text=True)
    assert models.get_activity_admin(aid)[7] == "draft"


def test_draft_unpublish_rejected(client, login):
    login(client, "superadmin")
    aid = _new_service_id(client)
    resp = client.post(f"/admin/services/{aid}/unpublish", follow_redirects=True)
    assert "僅已發布狀態可取消發布" in resp.get_data(as_text=True)
    assert models.get_activity_admin(aid)[7] == "draft"


def test_normal_delete_other_school_forbidden(client, login):
    login(client, "admin_community")
    aid = models._conn().execute(
        "SELECT id FROM activities WHERE title='AI 與公共服務應用講座'").fetchone()[0]
    assert client.post(f"/admin/services/{aid}/delete").status_code == 403
    assert models.get_activity_admin(aid) is not None


def test_super_delete_removes_row(client, login):
    login(client, "superadmin")
    aid = _new_service_id(client)
    assert client.post(f"/admin/services/{aid}/delete").status_code == 302
    assert models.get_activity_admin(aid) is None