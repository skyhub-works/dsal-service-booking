import pytest

import models


def _sample_data(school="社區服務中心"):
    return {"school": school, "title": "測試服務", "date": "2026-03-01",
            "category": "社區活動", "location": "測試地點"}


def test_created_at_column_exists_and_backfilled():
    cols = [r[1] for r in models._conn().execute("PRAGMA table_info(activities)")]
    assert "created_at" in cols
    rows = models._conn().execute("SELECT created_at FROM activities").fetchall()
    assert all(r[0] for r in rows)  # 既有 9 行已回填


def test_init_db_idempotent():
    models.init_db()
    models.init_db()  # 不拋錯
    assert models._conn().execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 9


def test_admins_seeded_with_hash():
    admins = models._conn().execute("SELECT username, password_hash, role, school FROM admins").fetchall()
    assert len(admins) == 5
    names = {a[0] for a in admins}
    assert names == {"superadmin", "admin_job", "admin_train", "admin_tour", "admin_community"}
    assert all(a[1] != "admin123" and a[1].startswith(("pbkdf2:", "scrypt:")) for a in admins)
    super_row = models.get_admin_by_username("superadmin")
    assert super_row[3] == "super"


def test_list_activities_admin_filters_school_and_includes_draft():
    new_id = models.create_activity(_sample_data())
    rows = models.list_activities_admin(school="社區服務中心")
    assert all(r[2] == "社區服務中心" for r in rows)
    assert any(r[0] == new_id and r[4] == "draft" for r in rows)
    assert all(r[1] != "AI 與公共服務應用講座" for r in rows)


def test_set_activity_status_rejects_invalid():
    with pytest.raises(ValueError):
        models.set_activity_status(1, "bogus")


def test_create_admin_duplicate_username_rejected():
    with pytest.raises(ValueError):
        models.create_admin("superadmin", "x", "normal", models.SCHOOLS[0])


def test_create_activity_defaults():
    new_id = models.create_activity(_sample_data())
    row = models.get_activity_admin(new_id)
    assert row is not None
    assert row[7] == "draft"      # status
    assert row[12] == 0           # registered
    assert row[18]                # created_at


def test_delete_activity_removes_row():
    new_id = models.create_activity(_sample_data())
    assert models.delete_activity(new_id) is True
    assert models.get_activity_admin(new_id) is None


def test_admin_crud_roundtrip():
    aid = models.create_admin("newadmin", "pw12345", "normal", models.SCHOOLS[1])
    rows = models.list_admins()
    assert any(r[0] == aid and r[1] == "newadmin" for r in rows)
    assert models.update_admin(aid, school=models.SCHOOLS[3], is_active=0) is True
    row = models.get_admin(aid)
    assert row[4] == models.SCHOOLS[3] and row[5] == 0


def test_update_activity_and_status():
    aid = models.create_activity(_sample_data())
    assert models.update_activity(aid, {"title": "改名"}) is True
    assert models.get_activity_admin(aid)[2] == "改名"
    assert models.set_activity_status(aid, "published") is True
    assert models.get_activity_admin(aid)[7] == "published"