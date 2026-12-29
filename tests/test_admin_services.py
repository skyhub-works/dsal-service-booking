import models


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