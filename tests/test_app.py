import pytest

import app as appmod
import models


@pytest.fixture(autouse=True)
def _db(tmp_path, monkeypatch):
    monkeypatch.setattr(models, "DB", str(tmp_path / "test.db"))
    models.init_db()


@pytest.fixture
def client():
    appmod.app.config["TESTING"] = True
    return appmod.app.test_client()


def test_index_renders(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "澳門公共服務預約助手" in r.get_data(as_text=True)


def test_search(client):
    r = client.get("/?q=文藝")
    text = r.get_data(as_text=True)
    assert "社區文藝匯演" in text
    assert "社區籃球友誼賽" not in text


def test_school_filter(client):
    r = client.get("/?school=勞工事務局就業中心")
    text = r.get_data(as_text=True)
    assert "AI 與公共服務應用講座" in text
    assert "社區文藝匯演" not in text


def test_detail_and_404(client):
    assert client.get("/activity/1").status_code == 200
    assert client.get("/activity/999").status_code == 404


# 註：收藏持久化尚無測試（種子缺陷未覆蓋），留 hotfix TDD 補紅→綠。