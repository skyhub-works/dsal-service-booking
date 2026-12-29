import pytest

import models


@pytest.fixture(autouse=True)
def _db(tmp_path, monkeypatch):
    """每個測試使用獨立的臨時資料庫。"""
    monkeypatch.setattr(models, "DB", str(tmp_path / "test.db"))
    models.init_db()


@pytest.fixture
def client():
    import app as app_module
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


@pytest.fixture
def login():
    """返回登錄 helper（Task 2.2 登錄路由實現後生效）。"""
    def _login(client, username, password="admin123"):
        return client.post(
            "/admin/login",
            data={"username": username, "password": password},
        )
    return _login