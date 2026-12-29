import os
import sqlite3

from werkzeug.security import generate_password_hash

# 域映射：activities 表＝公共服務/培訓/活動項目（脫敏示例）；school 欄＝服務機構
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")

SCHOOLS = ["勞工事務局就業中心", "職業培訓中心", "旅遊從業員培訓基地", "社區服務中心"]
CATEGORIES = ["職業培訓", "文康活動", "體育健康", "就業服務", "社區活動"]

# (school,title,date,category,location,desc,status,image,organizer,contact,capacity,registered,fee,deadline,tags,agenda,longdesc)
SEED = [
    ('勞工事務局就業中心', 'AI 與公共服務應用講座', '2026-01-10', '職業培訓', '就業中心演講廳', '探討 AI 在公共服務的應用。', "published", 'lecture',
     '勞工事務局就業中心', 'job@example.mo', 200, 156, '免費', '2026-01-08', 'AI|公共服務|培訓',
     '14:00 簽到|14:30 主題演講|15:30 圓桌討論|16:30 Q&A',
     '本講座邀請資訊部門與社會學者對談，探討人工智能在就業、隱私與公共治理帶來的機遇與挑戰。\n內容涵蓋機器學習基礎、算法偏見、以及澳門在智慧城市建設中的 AI 應用案例。\n適合對科技與公共服務議題感興趣的市民與職工參加，設現場問答環節。'),
    ('社區服務中心', '社區文藝匯演', '2026-01-15', '文康活動', '社區文康中心', '年度社區文藝匯演。', "published", 'concert',
     '社區服務中心', 'community@example.mo', 500, 412, 'MOP 20', '2026-01-12', '音樂|匯演|社區',
     '18:30 入場|19:00 初賽表演|20:30 評審點評|21:00 頒獎',
     '年度社區文藝匯演匯聚各社區歌唱好手，經初賽選拔後於文康中心舉行決賽。\n設專業音響與燈光舞台，邀請音樂人擔任評審，觀眾可現場投票支持喜愛表演者。\n優勝者將代表社區參加跨區文藝交流活動。'),
    ('旅遊從業員培訓基地', '旅遊酒店業就業配對博覽', '2026-01-18', '就業服務', '培訓基地展覽廳', '旅遊酒店業招聘對接。', "published", 'career',
     '旅遊從業員培訓基地', 'tour@example.mo', 300, 268, '免費', '2026-01-15', '就業|旅遊|酒店',
     '10:00 開幕|10:30 企業展位對接|13:00 履歷工作坊|15:00 模擬面試',
     '博覽邀請本地酒店、旅行社與會展企業設展位，提供實習與全職職位對接。\n設履歷診斷與模擬面試工作坊，協助求職者提升求職技巧。\n參展企業涵蓋旅遊、酒店、會展與文創等範疇。'),
    ('社區服務中心', '社區籃球友誼賽', '2026-01-20', '體育健康', '社區體育館', '社區籃球友誼賽。', "published", 'sports',
     '社區服務中心', 'community@example.mo', 400, 305, 'MOP 10', '2026-01-18', '籃球|社區|友誼',
     '15:00 熱身|15:30 上半場|16:30 中場表演|17:00 下半場|18:00 頒獎',
     '社區籃球友誼賽由主場迎戰友區代表隊，設男子組與女子組賽事。\n中場設啦啦隊與觀眾互動環節，歡迎市民入場支持。\n賽事採國際籃聯規則，設專業裁判與計時系統。'),
    ('職業培訓中心', '青少年 STEM 機器人工作坊', '2026-01-22', '社區活動', '培訓中心實驗樓', '動手組裝入門機器人。', "published", 'robotics',
     '職業培訓中心', 'train@example.mo', 40, 38, 'MOP 50', '2026-01-19', '機器人|動手|STEM',
     '14:00 講解原理|14:30 分組組裝|16:00 編程調試|17:00 成果展示',
     '工作坊帶領參加者從零組裝一台入門級機械臂，學習伺服馬達控制與基礎編程。\n名額有限，採小組制，每組獲配一套零件與工具。\n完成後可參加中心內機器人競賽選拔。'),
    ('職業培訓中心', '服務設計思維培訓', '2026-01-25', '職業培訓', '培訓中心演講廳', '設計思維方法論培訓。', "published", 'design',
     '職業培訓中心', 'train@example.mo', 120, 87, '免費', '2026-01-23', '設計|創新|方法論',
     '14:00 方法論講解|15:00 案例拆解|15:45 小組練習|16:30 分享',
     '培訓介紹設計思維五階段（同理、定義、發想、原型、測試），並以本地公共服務案例拆解。\n設小組練習環節，參加者即場運用方法解決一個真實問題。\n適合設計、商科與工程背景市民與職工。'),
    ('旅遊從業員培訓基地', '廚藝培訓成果展示日', '2026-01-28', '文康活動', '培訓基地實習廚房', '學員廚藝成果展示。', "published", 'culinary',
     '旅遊從業員培訓基地', 'tour@example.mo', 80, 74, 'MOP 30', '2026-01-25', '廚藝|展示|品嚐',
     '11:00 現場烹飪演示|12:00 成果品嚐|13:00 評審交流|14:00 頒獎',
     '廚藝展示日由實習廚房學員現場烹調拿手菜式，涵蓋中葡fusion與本地特色菜。\n設品嚐環節與評審交流，觀眾可近距離觀摩廚藝技巧。\n門票含品嚐份額，名額有限。'),
    ('勞工事務局就業中心', '創業輔導與就業分享會', '2026-02-01', '就業服務', '就業中心會議廳', '創業與就業經驗分享。', "published", 'startup',
     '勞工事務局就業中心', 'job@example.mo', 100, 61, '免費', '2026-01-29', '創業|就業|分享',
     '14:00 導師分享|15:00 圓桌對談|16:00 項目對接|17:00 自由交流',
     '分享會邀請三位創業導師講述從項目到公司營運的歷程，涵蓋融資、團隊與市場驗證。\n設項目對接環節，創業團隊可與導師配對。\n歡迎有創業或轉業意向的市民參加。'),
    ('社區服務中心', '職工馬拉松訓練營', '2026-02-05', '體育健康', '社區運動場', '備戰社區馬拉松。', "published", 'marathon',
     '社區服務中心', 'community@example.mo', 60, 52, 'MOP 20', '2026-02-02', '跑步|訓練|馬拉松',
     '07:00 熱身|07:30 分組訓練|09:00 技術講解|09:30 放鬆拉伸',
     '訓練營由專業教練帶領，備戰社區馬拉松，涵蓋配速、耐力與跑姿技術。\n按程度分組訓練，設體能評估與個別建議。\n適合初跑者與進階跑者。'),
]

COLS = ("school,title,date,category,location,desc,status,image,organizer,contact,"
        "capacity,registered,fee,deadline,tags,agenda,longdesc")

# 后台种子账号：(username, password, role, school)；默认密码仅供演示
ADMIN_SEED = [
    ("superadmin", "admin123", "super", None),
    ("admin_job", "admin123", "normal", SCHOOLS[0]),
    ("admin_train", "admin123", "normal", SCHOOLS[1]),
    ("admin_tour", "admin123", "normal", SCHOOLS[2]),
    ("admin_community", "admin123", "normal", SCHOOLS[3]),
]


def _conn():
    return sqlite3.connect(DB)


def init_db():
    with _conn() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS activities ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, school TEXT, title TEXT, date TEXT, "
            "category TEXT, location TEXT, desc TEXT, status TEXT, image TEXT, organizer TEXT, "
            "contact TEXT, capacity INTEGER, registered INTEGER, fee TEXT, deadline TEXT, "
            "tags TEXT, agenda TEXT, longdesc TEXT)"
        )
        # 幂等演进：旧库补 created_at 栏并回填既有行
        cols = [r[1] for r in c.execute("PRAGMA table_info(activities)")]
        if "created_at" not in cols:
            c.execute("ALTER TABLE activities ADD COLUMN created_at TEXT")
        c.execute("UPDATE activities SET created_at=datetime('now') WHERE created_at IS NULL")
        if c.execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 0:
            c.executemany(f"INSERT INTO activities ({COLS}) VALUES ({','.join('?'*17)})", SEED)
            c.execute("UPDATE activities SET created_at=datetime('now') WHERE created_at IS NULL")
        c.execute(
            "CREATE TABLE IF NOT EXISTS admins ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password_hash TEXT, "
            "role TEXT, school TEXT, is_active INTEGER DEFAULT 1, created_at TEXT)"
        )
        if c.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO admins (username, password_hash, role, school, created_at) "
                "VALUES (?, ?, ?, ?, datetime('now'))",
                [(u, generate_password_hash(p), r, s) for u, p, r, s in ADMIN_SEED],
            )


def query_activities(q=None, school=None, category=None):
    sql = ("SELECT id,school,title,date,category,location,desc,image,capacity,registered FROM activities "
           "WHERE status='published'")
    args = []
    if q:
        sql += " AND (title LIKE ? OR desc LIKE ?)"
        args += [f"%{q}%", f"%{q}%"]
    if school:
        sql += " AND school=?"
        args.append(school)
    if category:
        sql += " AND category=?"
        args.append(category)
    sql += " ORDER BY date DESC, id DESC"
    with _conn() as c:
        return c.execute(sql, args).fetchall()


def get_activity(aid):
    with _conn() as c:
        return c.execute(
            "SELECT id,school,title,date,category,location,desc,status,image,organizer,contact,"
            "capacity,registered,fee,deadline,tags,agenda,longdesc "
            "FROM activities WHERE id=? AND status='published'", (aid,)
        ).fetchone()


ADMIN_COLS = "id,username,password_hash,role,school,is_active"


def get_admin_by_username(username):
    with _conn() as c:
        return c.execute(
            f"SELECT {ADMIN_COLS} FROM admins WHERE username=?", (username,)
        ).fetchone()


def get_admin(aid):
    with _conn() as c:
        return c.execute(
            f"SELECT {ADMIN_COLS} FROM admins WHERE id=?", (aid,)
        ).fetchone()


# 状态白名单；前台仅展示 published
STATUSES = ("draft", "published", "ended", "cancelled")

# 可由表单写入的内容栏（status/registered 由系统控制）
_CONTENT_COLS = tuple(c for c in COLS.split(",") if c not in ("status", "registered"))


def list_admins():
    with _conn() as c:
        return c.execute(
            "SELECT id,username,role,school,is_active,created_at FROM admins ORDER BY id"
        ).fetchall()


def create_admin(username, password, role, school):
    try:
        with _conn() as c:
            cur = c.execute(
                "INSERT INTO admins (username,password_hash,role,school,created_at) "
                "VALUES (?,?,?,?,datetime('now'))",
                (username, generate_password_hash(password), role, school),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(f"用戶名已存在：{username}")


def update_admin(aid, school=None, is_active=None):
    sets, args = [], []
    if school is not None:
        sets.append("school=?")
        args.append(school)
    if is_active is not None:
        sets.append("is_active=?")
        args.append(is_active)
    if not sets:
        return False
    args.append(aid)
    with _conn() as c:
        cur = c.execute(f"UPDATE admins SET {','.join(sets)} WHERE id=?", args)
        return cur.rowcount > 0


def list_activities_admin(school=None):
    sql = "SELECT id,title,school,date,status,created_at FROM activities"
    args = []
    if school:
        sql += " WHERE school=?"
        args.append(school)
    sql += " ORDER BY created_at DESC, id DESC"
    with _conn() as c:
        return c.execute(sql, args).fetchall()


def get_activity_admin(aid):
    with _conn() as c:
        return c.execute(
            f"SELECT id,{COLS},created_at FROM activities WHERE id=?", (aid,)
        ).fetchone()


def create_activity(data):
    cols = [c for c in _CONTENT_COLS if c in data]
    values = [data[c] for c in cols]
    sql = (f"INSERT INTO activities ({','.join(cols)},status,registered,created_at) "
           f"VALUES ({','.join('?' * len(cols))},'draft',0,datetime('now'))")
    with _conn() as c:
        return c.execute(sql, values).lastrowid


def update_activity(aid, data):
    cols = [c for c in _CONTENT_COLS if c in data]
    if not cols:
        return False
    args = [data[c] for c in cols] + [aid]
    with _conn() as c:
        cur = c.execute(
            f"UPDATE activities SET {','.join(c + '=?' for c in cols)} WHERE id=?", args
        )
        return cur.rowcount > 0


def delete_activity(aid):
    with _conn() as c:
        return c.execute("DELETE FROM activities WHERE id=?", (aid,)).rowcount > 0


def set_activity_status(aid, status):
    if status not in STATUSES:
        raise ValueError(f"非法狀態：{status}")
    with _conn() as c:
        return c.execute(
            "UPDATE activities SET status=? WHERE id=?", (status, aid)
        ).rowcount > 0