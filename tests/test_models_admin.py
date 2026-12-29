import models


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