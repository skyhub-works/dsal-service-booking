"""Issue#2（BUG-01）回歸：收藏狀態必須持久化，刷新後保留。

項目測試棧為純 pytest（無 JS runner），此處以持久化契約守衛防止
app.js 回退為純內存 Set；真實刷新行為由瀏覽器驗證補足（見 tasks 3.1）。
"""

import pytest

import app as appmod


@pytest.fixture
def client():
    appmod.app.config["TESTING"] = True
    return appmod.app.test_client()


def _app_js(client):
    r = client.get("/static/js/app.js")
    assert r.status_code == 200
    return r.get_data(as_text=True)


def test_favorites_saved_to_localstorage(client):
    """點擊收藏後必須寫入 localStorage（鍵 dsal_favs），而非僅存內存。"""
    js = _app_js(client)
    assert "localStorage.setItem" in js
    assert "dsal_favs" in js


def test_favorites_loaded_on_init(client):
    """頁面載入時必須從 localStorage 還原收藏（刷新後仍在）。"""
    js = _app_js(client)
    assert "localStorage.getItem" in js
    assert "loadFavs()" in js