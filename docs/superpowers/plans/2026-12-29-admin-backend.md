---
change: admin-backend
design-doc: docs/openspec/changes/admin-backend/design.md
base-ref: 0536f34d887352537439879ebfd1f4f539335263
archived-with: 2026-12-29-admin-backend
---

# admin-backend 實施計劃

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps are plain numbered actions; task completion is tracked only in tasks.md via comet-task refs.

**Goal:** 為澳門公共服務預約助手新增後台管理系統（登錄鑑權、服務 CRUD＋四狀態、五欄列表、super/normal 權限、賬號管理、前后台分離）。

**Architecture:** 單體 Flask 內以 `admin/` blueprint（url_prefix=/admin）＋獨立模板目錄承載後台；models.py 擴展 admins 表與 activities.created_at（init_db 幂等演進）；Flask 簽名 session＋Werkzeug 密碼哈希；裝飾器分層鑑權，normal 機構範圍強制 403。

**Tech Stack:** Flask 3 / SQLite / Jinja2 / Tailwind(CDN) / pytest；零新依賴。

**Spec:** docs/openspec/changes/admin-backend/design.md（唯一正式設計）；行為規格 docs/openspec/changes/admin-backend/specs/{admin-auth,service-admin,admin-accounts}/spec.md

<!-- comet-task-authority: docs/openspec/changes/admin-backend/tasks.md -->

## Global Constraints

- 零新第三方依賴；requirements.txt 不改。
- 前台路由與查詢行為零回歸：`query_activities`/`get_activity` 簽名與 SQL 不動；既有 4 測試不改。
- 狀態白名單 `("draft","published","ended","cancelled")`；前台僅見 published。
- normal 越權一律 HTTP 403；未登入後台請求重定向 `/admin/login`。
- 密碼僅以 `werkzeug.security.generate_password_hash` 哈希存儲。
- 種子賬號：superadmin＋admin_job/admin_train/admin_tour/admin_community，默認密碼 `admin123`。
- 所有 git 命令帶 `-c safe.directory=D:/my_code/Qoder/Lesson_demo/dsal-service-booking`（沙箱 ownership 豁免，不改全局配置）。
- 測試命令一律 `.\.venv\Scripts\python.exe -m pytest`（虛擬環境）。
- 產物與代碼註釋語言：zh-CN（代碼標識符英文）。

## Review Focus

1. normal 以偽造 school 欄位創建/編輯他機構服務 → 必須 403 且數據不變（3.2/3.3 測試覆蓋）。
2. 停用賬號的既有 session 繼續操作 → 下一請求即視為未登入（2.2/4.1 測試覆蓋）。
3. 非法狀態值/非法流轉（如 draft 直接 unpublish）→ 拒絕且數據不變（1.3/3.3 測試覆蓋）。
4. 旧庫（無 created_at/admins）升級 → init_db 幂等，重复执行不报错不重复种子（1.1/1.2 測試覆蓋）。
5. 登錄錯誤提示区分「用戶不存在/密碼錯」→ 統一通用錯誤防枚舉（2.2 測試覆蓋）。

---

### Task 1.1: activities 加 created_at（幂等遷移）

<!-- comet-task-ref:57ccf1b9-1f2b-44c3-8bb5-61f82c520849 -->

**Files:**
- Modify: `models.py`（init_db）
- Test: `tests/test_models_admin.py`（新建）＋`tests/conftest.py`（新建，共享 fixture）

**Interfaces:**
- Produces: `init_db()` 冪等保證 activities 含 `created_at TEXT`；tests/conftest.py 提供 autouse `_db(tmp_path, monkeypatch)`（monkeypatch models.DB＋init_db）、`client`（app.test_client, TESTING=True）、`login(client, username, password="admin123")` helper（POST /admin/login，Task 2.2 後生效）。

**Step 1: 寫失敗測試** tests/conftest.py 按上述 fixture 建立（login helper 先定義）；tests/test_models_admin.py：

```python
import models

def test_created_at_column_exists_and_backfilled():
    cols = [r[1] for r in models._conn().execute("PRAGMA table_info(activities)")]
    assert "created_at" in cols
    rows = models._conn().execute("SELECT created_at FROM activities").fetchall()
    assert all(r[0] for r in rows)  # 既有 9 行已回填

def test_init_db_idempotent():
    models.init_db(); models.init_db()  # 不拋錯
    assert models._conn().execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 9
```

**Step 2: RED** — `.\.venv\Scripts\python.exe -m pytest tests/test_models_admin.py -q`，預期 FAIL（created_at 不存在）。
**Step 3: 實現** — init_db 內建表後：`PRAGMA table_info(activities)` 無 created_at 則 `ALTER TABLE activities ADD COLUMN created_at TEXT`，並 `UPDATE activities SET created_at=datetime('now') WHERE created_at IS NULL`。
**Step 4: GREEN＋回歸** — 同命令 PASS；`.\.venv\Scripts\python.exe -m pytest -q` 既有 4＋新 2 全綠。
**Step 5: Commit** — `git -c safe.directory=... add models.py tests/conftest.py tests/test_models_admin.py; git -c ... commit -m "feat(models): activities.created_at 幂等遷移"`

### Task 1.2: admins 表＋種子賬號

<!-- comet-task-ref:45543dd4-b793-4f39-93b2-ac1e57e2be9f -->

**Files:**
- Modify: `models.py`
- Test: `tests/test_models_admin.py`

**Interfaces:**
- Produces: `ADMIN_SEED`（(username, password, role, school)×5，school 用 SCHOOLS 原值）；admins 表 `(id INTEGER PK, username TEXT UNIQUE, password_hash TEXT, role TEXT, school TEXT, is_active INTEGER DEFAULT 1, created_at TEXT)`；`get_admin_by_username(username)`/`get_admin(aid)` 返回 tuple `(id, username, password_hash, role, school, is_active)` 或 None。

**Step 1: 寫失敗測試**：

```python
def test_admins_seeded_with_hash():
    admins = models._conn().execute("SELECT username, password_hash, role, school FROM admins").fetchall()
    assert len(admins) == 5
    names = {a[0] for a in admins}
    assert names == {"superadmin", "admin_job", "admin_train", "admin_tour", "admin_community"}
    assert all(a[1] != "admin123" and a[1].startswith(("pbkdf2:", "scrypt:")) for a in admins)
    super_row = models.get_admin_by_username("superadmin")
    assert super_row[3] == "super"
```

**Step 2: RED** — pytest 該文件，FAIL（admins 表不存在）。
**Step 3: 實現** — init_db 建 admins 表；空表時以 generate_password_hash 插入 ADMIN_SEED（superadmin role=super school=None；其餘 role=normal school=對應 SCHOOLS 值）；實現兩個查詢函數。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(models): admins 表與種子賬號`

### Task 1.3: 管理端數據函數

<!-- comet-task-ref:247179f1-497d-4e4c-acb4-a2b075f658e9 -->

**Files:**
- Modify: `models.py`
- Test: `tests/test_models_admin.py`

**Interfaces:**
- Produces:
  - `STATUSES = ("draft","published","ended","cancelled")`
  - `list_admins()` → rows `(id, username, role, school, is_active, created_at)`
  - `create_admin(username, password, role, school)` → new id；用戶名重複 raise `ValueError`
  - `update_admin(aid, school=None, is_active=None)` → bool（僅更新傳入欄位）
  - `list_activities_admin(school=None)` → rows `(id, title, school, date, status, created_at)`，ORDER BY created_at DESC, id DESC，含全部狀態
  - `get_activity_admin(aid)` → 全 18 欄 tuple 或 None（不限狀態）
  - `create_activity(data: dict)` → new id；status=draft、registered=0、created_at=now；data 鍵＝COLS 中內容欄位
  - `update_activity(aid, data: dict)` → bool
  - `delete_activity(aid)` → bool
  - `set_activity_status(aid, status)` → bool；status 不在 STATUSES raise `ValueError`

**Step 1: 寫失敗測試** — 覆蓋：list_activities_admin(school="社區服務中心") 僅返回該機構且含 draft（先 create_activity 一筆）；set_activity_status 非法值 raise ValueError；create_admin 重複用戶名 raise ValueError；create_activity 默認 status=draft/registered=0/created_at 非空；delete_activity 後 get_activity_admin 為 None。
**Step 2: RED** — FAIL（函數不存在）。
**Step 3: 實現** — 按上述簽名實現；SQL 參數化；update 僅允許 COLS 白名單欄位。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(models): 管理端數據函數與狀態白名單`

### Task 2.1: admin/ 包＋blueprint 掛載

<!-- comet-task-ref:d1056de7-2525-47a1-9d34-8d6d0f1e2e9a -->

**Files:**
- Create: `admin/__init__.py`、`admin/auth.py`、`admin/views.py`（佔位路由）
- Modify: `app.py`
- Test: `tests/test_admin_auth.py`（新建）

**Interfaces:**
- Produces: `admin.bp = Blueprint("admin", __name__, url_prefix="/admin", template_folder="templates")`；app.py `app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")`＋`app.register_blueprint(admin.bp)`；`admin/auth.py` 導出 `current_admin()`（session["admin_id"] 查庫，is_active=0 或不存在返回 None）。

**Step 1: 寫失敗測試** — `client.get("/admin/")` 未登入 → 302 且 Location 含 `/admin/login`（此時路由尚未實現，先以 404 失敗）。
**Step 2: RED** — FAIL。
**Step 3: 實現** — 建包與 blueprint；views.py 暫放 `/` 路由（login_required 保護，先返回佔位字串）；auth.py 實現 current_admin＋login_required（未登入 redirect 字面路徑 "/admin/login"，避免 login 路由尚未存在的 url_for 依賴；Task 2.2 補 login 路由）；app.py 掛載。
**Step 4: GREEN＋回歸** — 全量 pytest 綠（既有 4 不受影響）。
**Step 5: Commit** — `feat(admin): blueprint 骨架與掛載`

### Task 2.2: 登錄/登出＋裝飾器＋登錄頁

<!-- comet-task-ref:8ede404e-bc07-4025-b03a-e272ea41bc38 -->

**Files:**
- Modify: `admin/auth.py`
- Create: `admin/templates/admin/base.html`、`admin/templates/admin/login.html`
- Test: `tests/test_admin_auth.py`

**Interfaces:**
- Produces: `login_required`（未登入/停用 → redirect url_for("admin.login")）、`super_required`（非 super → abort(403)）；路由 `GET/POST /admin/login`（表單 username/password；成功 session["admin_id"]=id → redirect /admin/）、`POST /admin/logout`（session.clear → redirect login）；conftest `login()` helper 生效。base.html 含 flash 區塊與 role 感知導航佔位（Task 4.2 完善）。

**Step 1: 寫失敗測試** — 登錄成功 302→/admin/；錯誤密碼 200 且含通用錯誤文案「用戶名或密碼錯誤」；不存在用戶名同樣文案（防枚舉）；停用賬號（update_admin is_active=0）登錄拒絕；未登入 /admin/ 302；登出後 /admin/ 302；session 中 admin_id 對應賬號被停用後請求 302。
**Step 2: RED** — FAIL。
**Step 3: 實現** — check_password_hash 比對；通用錯誤 flash；login.html 表單（Tailwind 簡潔樣式）；裝飾器按 Interfaces。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 登錄登出與鑑權裝飾器`

### Task 2.3: 前台入口鏈接

<!-- comet-task-ref:a2c01535-f6f4-43cf-85f9-34c44d633628 -->

**Files:**
- Modify: `templates/index.html`（僅導航區）
- Test: `tests/test_app.py` 不改；斷言放 `tests/test_admin_auth.py`

**Step 1: 寫失敗測試** — `client.get("/")` 200 且 HTML 含 `href="/admin"`。
**Step 2: RED** — FAIL。
**Step 3: 實現** — index.html 導航加「管理後台」鏈接指向 /admin，其餘不動。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(frontend): 導航加管理後台入口`

### Task 3.1: 後台服務列表頁（五欄＋角色範圍）

<!-- comet-task-ref:51f928b6-8e07-47f5-abe1-f4486d3b27a0 -->

**Files:**
- Modify: `admin/views.py`
- Create: `admin/templates/admin/services.html`
- Test: `tests/test_admin_services.py`（新建）

**Interfaces:**
- Consumes: `models.list_activities_admin(school=None)`、`current_admin()`
- Produces: `GET /admin/`（login_required）渲染 services.html；super 傳 school=None，normal 傳本人 school；模板五欄表頭：服務名稱/服務機構/服務時間/當前狀態/創建時間；狀態中文映射 draft=草稿/published=已發布/ended=已結束/cancelled=已取消。

**Step 1: 寫失敗測試** — super 登錄列表含全部 9 筆種子與五欄表頭文案；normal（admin_community）登錄僅見社区服務中心 3 筆，不出現「AI 與公共服務應用講座」；未登入 302。
**Step 2: RED** — FAIL。
**Step 3: 實現** — 路由按角色傳 school；模板表格五欄＋操作列佔位（Task 3.2/3.3 填充）。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 五欄服務列表與角色範圍`

### Task 3.2: 服務創建/編輯表單

<!-- comet-task-ref:5ecce39e-48b0-4c89-ab89-e85b48e53d01 -->

**Files:**
- Modify: `admin/views.py`
- Create: `admin/templates/admin/service_form.html`
- Test: `tests/test_admin_services.py`

**Interfaces:**
- Consumes: `models.create_activity/update_activity/get_activity_admin`、`models.SCHOOLS/CATEGORIES`
- Produces: `GET/POST /admin/services/new`、`GET/POST /admin/services/<int:aid>/edit`（login_required）。必填 title/school/date/category/location，缺失 → flash 錯誤重渲染；normal 創建時 school 強制本人機構，表單 school≠本人 → abort(403)；normal 編輯目標行 school≠本人 → abort(403)；成功 → redirect /admin/。

**Step 1: 寫失敗測試** — super 創建合法表單 → 302，新行 status=draft、前台不可見；缺 title → 200 含錯誤提示且行數不變；normal 為他機構創建 → 403；normal 編輯本機構 → 302 且更新生效；normal 編輯他機構 → 403 且數據不變。
**Step 2: RED** — FAIL。
**Step 3: 實現** — 表單模板（欄位見 design.md 實現級細節 9；normal 的 school 下拉禁用並以隱藏值提交本人機構）；路由按 Interfaces 校驗。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 服務創建編輯與機構強制`

### Task 3.3: 發布/取消發布/狀態/刪除

<!-- comet-task-ref:9d511595-5b29-45c5-92f9-608fedc823ed -->

**Files:**
- Modify: `admin/views.py`、`admin/templates/admin/services.html`（操作列）
- Test: `tests/test_admin_services.py`

**Interfaces:**
- Produces: POST 路由 `/admin/services/<int:aid>/publish`（僅 draft→published）、`/unpublish`（僅 published→draft）、`/status`（表單 status，白名單任意切換）、`/delete`；全部 login_required＋歸屬檢查（normal 越權 403）；非法流轉/非法值 → flash 錯誤不修改；模板操作按鈕 POST 表單，刪除帶 onsubmit confirm。

**Step 1: 寫失敗測試** — 完整鏈路：super 創建→publish→前台 `/` 可見且 `/activity/<id>` 200→unpublish→前台 404；set status=ended→前台隱藏；status=非法值→數據不變含錯誤提示；draft 直接 unpublish→拒絕；normal 刪除他機構→403 且行仍在；super 刪除→行消失。
**Step 2: RED** — FAIL。
**Step 3: 實現** — 四個 POST 路由＋模板操作列；流轉校驗在路由層（models.set_activity_status 只管白名單）。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 發布流轉與刪除`

### Task 4.1: 賬號管理（僅 super）

<!-- comet-task-ref:c58c63a5-af5b-4ff0-a8ad-76585f15b8e5 -->

**Files:**
- Modify: `admin/views.py`
- Create: `admin/templates/admin/accounts.html`、`admin/templates/admin/account_form.html`
- Test: `tests/test_admin_accounts.py`（新建）

**Interfaces:**
- Consumes: `models.list_admins/create_admin/update_admin/get_admin`
- Produces: `GET /admin/accounts`、`GET/POST /admin/accounts/new`、`GET/POST /admin/accounts/<int:aid>/edit`（super_required；編輯可改 school/is_active；新建角色固定 normal）。重複用戶名 → flash 錯誤；停用後該賬號登錄拒絕且既有 session 失效。

**Step 1: 寫失敗測試** — super 賬號列表含 5 種子；super 建號 newadmin绑定職業培訓中心→該號登錄後列表僅見該機構；重複用戶名→拒絕且數量不變；停用 admin_job→其登錄拒絕、既有 session 請求 302；改绑 admin_train 到社區服務中心→其列表範圍隨之變化；normal 訪問 accounts/new/edit 全 403。
**Step 2: RED** — FAIL。
**Step 3: 實現** — 路由＋模板；ValueError 捕獲轉 flash。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 賬號管理與停用生效`

### Task 4.2: 角色感知導航

<!-- comet-task-ref:4e00e998-3a13-4e52-aa89-3b734fc9fd98 -->

**Files:**
- Modify: `admin/templates/admin/base.html`
- Test: `tests/test_admin_accounts.py`

**Interfaces:**
- Consumes: `current_admin()` 注入模板（blueprint context_processor 或視圖傳參）
- Produces: base.html 導航：服務列表（全員）、賬號管理（僅 super）、登出按鈕（POST 表單）＋當前用戶名/角色顯示。

**Step 1: 寫失敗測試** — super 頁面含「賬號管理」鏈接；normal 頁面不含；兩者均含登出表單。
**Step 2: RED** — FAIL。
**Step 3: 實現** — context_processor 注入 current_admin；base.html 條件渲染。
**Step 4: GREEN＋回歸** — 全量 pytest 綠。
**Step 5: Commit** — `feat(admin): 角色感知導航`

### Task 5.1: README 與架構文檔

<!-- comet-task-ref:052e9bb1-e896-434d-8920-de7320a065ae -->

**Files:**
- Modify: `README.md`、`docs/architecture.md`

**Interfaces:**
- Consumes: 已實現的入口/賬號/目錄結構

**Step 1: 更新文檔** — README：後台入口 /admin、默認賬號表（5 賬號＋admin123＋「僅演示，生產必改」警示）、SECRET_KEY 環境變量說明、權限說明（super/normal＋403）、新目錄結構（admin/ 包）；architecture.md：Stage 1 落地描述（session/role/school scoped/blueprint 分離）。
**Step 2: 驗證** — 按 README 記載賬號用測試客戶端實際登錄成功（pytest 已覆蓋，核對文案與實現一致）。
**Step 3: Commit** — `docs: 後台管理使用說明與架構落地`

### Task 5.2: 全量集成驗證

<!-- comet-task-ref:29bda7b3-96c3-4e25-bc36-0c8a04921f3a -->

**Files:** 無新改動（驗證任務）

**Step 1: 全量測試** — `.\.venv\Scripts\python.exe -m pytest -q` 全綠，記錄實際通過數。
**Step 2: 瀏覽器主鏈路** — 啟動 `.\.venv\Scripts\python.exe app.py`（port 5001），走通：superadmin 登錄→創建服務→發布→前台可見→取消發布→前台隱藏；normal 登錄僅見本機構。截圖存證。
**Step 3: 勾選與證據** — 全部任務勾選 tasks.md，記錄檢查結果供 complete-build 提交。
