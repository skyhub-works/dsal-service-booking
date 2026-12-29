"""Issue#3：列表卡片狀態徽章與剩餘名額（僅展示層派生）。"""
import sqlite3

import models


def _set_registered(aid, registered):
    with sqlite3.connect(models.DB) as c:
        c.execute("UPDATE activities SET registered=? WHERE id=?", (registered, aid))


def test_open_for_registration_badge(client):
    # 講座 200 名額已報 156 → 剩餘 44 > 20（10%）→ 報名中
    text = client.get("/").get_data(as_text=True)
    assert "報名中" in text
    assert "剩餘 44 個名額" in text


def test_almost_full_badge(client):
    # 機器人工作坊 40 名額已報 38 → 剩餘 2 ≤ 4（10%）→ 即將滿額
    text = client.get("/").get_data(as_text=True)
    assert "即將滿額" in text
    assert "剩餘 2 個名額" in text


def test_full_badge_no_negative(client):
    # registered 超過 capacity → 已滿，剩餘顯示 0，不出現負數
    _set_registered(1, 250)
    text = client.get("/").get_data(as_text=True)
    assert "已滿" in text
    assert "剩餘 0 個名額" in text
    assert "剩餘 -" not in text


def test_badge_survives_search_filter(client):
    text = client.get("/?q=機器人").get_data(as_text=True)
    assert "即將滿額" in text
    assert "剩餘 2 個名額" in text
    assert "社區文藝匯演" not in text


def test_detail_related_cards_unchanged(client):
    # 詳情頁關聯卡片（同類型服務）零回歸：欄位尾部追加不破壞既有索引
    r = client.get("/activity/1")
    assert r.status_code == 200
    text = r.get_data(as_text=True)
    assert "同類型服務" in text
    assert "服務設計思維培訓" in text
    assert "/static/img/design.jpg" in text