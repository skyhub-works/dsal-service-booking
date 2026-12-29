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