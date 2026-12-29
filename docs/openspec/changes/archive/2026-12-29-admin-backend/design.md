---
comet_change: admin-backend
role: technical-design
canonical_spec: openspec
archived-with: 2026-12-29-admin-backend
status: final
---

# Design

## Context

見 proposal.md「Why」。現狀約束：單體 Flask（app.py 兩條前台路由）＋ models.py 直連 SQLite；`activities` 已有 `status` 欄但無 `created_at`；無任何認證設施；tests 4 passed 綠基線；CI 只跑 pytest。architecture.md 已定方向：admin session＋role(super/normal)＋school scoped、blueprint 前后台分離。

## Goals / Non-Goals

**Goals:**
- 後台能力完整落地（登錄/鑑權/CRUD/狀態/五欄列表/賬號管理），驗收場景見 specs。
- 前台代碼路徑與行為零回歸；後台代碼獨立成包，邊界清晰。
- 不引入新第三方依賴，保持 SQLite 單文件部署。

**Non-Goals:**
- 不做 CSRF token 體系、登錄限流、密碼重置郵件等生產級加固（演示項目，見風險）。
- 不做前台用戶體系、報名流程、收藏持久化。
- 不引入 ORM 或數據庫遷移框架。

## Decisions

1. **認證：Flask 簽名 session＋Werkzeug 密碼哈希**
   - `app.secret_key` 從環境變量 `SECRET_KEY` 讀取，缺省用開發常量（README 註明生產必改）。
   - session 存 `admin_id`；每次請求按 id 查庫驗證賬號仍啟用（停用即時失效，滿足 admin-accounts 規格）。
   - 密碼用 `werkzeug.security.generate_password_hash / check_password_hash`（Flask 自帶，零新依賴）。
   - 備選 Flask-Login：功能過剩且新增依賴，棄。
2. **結構：`admin/` 包＋Blueprint（url_prefix=`/admin`）＋獨立模板**
   - `admin/__init__.py`（blueprint 定義）、`admin/auth.py`（登錄/登出/裝飾器）、`admin/views.py`（服務與賬號管理路由）、`admin/templates/admin/`（login/list/form/accounts 等模板）。
   - app.py 僅註冊 blueprint；前台路由、templates/ 不動。
   - 備選「雙 app」或獨立服務：部署複雜化，與單體現狀不匹配，棄。
3. **權限：裝飾器分層**
   - `login_required`：未登入重定向登錄頁；`super_required`：非 super 返回 403。
   - 服務歸屬檢查統一在數據訪問入口：normal 的查詢/寫入一律帶 `school=本人機構` 約束，越權读写返回 403（而非靜默過濾），保證驗收可測。
4. **數據：admins 新表＋activities 加欄，init_db 幂等演进**
   - `admins(id, username UNIQUE, password_hash, role, school, is_active, created_at)`。
   - `activities` 加 `created_at TEXT`；用 `PRAGMA table_info` 檢測缺欄則 `ALTER TABLE ADD COLUMN`，既有行回填種子日期，保持 init_db 可重複執行。
   - 種子賬號：`superadmin`＋4 機構管理員（用戶名如 `admin_job` 等），默認密碼統一演示值，README 記載。
   - 備選獨立遷移腳本：demo 規模下 init_db 幂等加欄更簡，棄。
5. **狀態機：四狀態直接流轉**
   - `STATUSES = (draft, published, ended, cancelled)`；發布＝draft→published，取消發布＝published→draft，「設置狀態」允許四值任意切換（服務端白名單校驗）。
   - 前台查詢已有 `status='published'` 過濾，無需改動即滿足「非 published 不可見」。
6. **表單與頁面：服務端渲染 Jinja2＋Tailwind(CDN)**
   - 與前台技術棧一致；刪除用 POST＋前端 confirm；操作結果用 flash 提示。
   - 服務表單覆蓋現有 17 欄中的內容欄位；`registered` 等運營欄位給默認值。

## 實現級細節（Design 階段深化，均屬已批准方案內細化）

1. **會話校驗**：session 僅存 `admin_id`；`login_required` 每請求按 id 查庫，賬號不存在或 `is_active=0` 視為未登入（重定向登錄頁）——停用即時失效，無需服務端 session 存儲。
2. **登錄失敗路徑**：用戶名不存在與密碼錯誤返回同一通用錯誤（防賬號枚舉）；停用賬號同樣拒絕；比對用 `check_password_hash`。
3. **normal 範圍強制**：列表查詢帶 school 過濾；編輯/刪除/狀態操作先取目標行，`school≠本人機構` → `abort(403)`；創建時 normal 的 school 以 session 為準，表單提交他機構 → 403。super 不受限。
4. **種子賬號**：`superadmin`；`admin_job`（勞工事務局就業中心）、`admin_train`（職業培訓中心）、`admin_tour`（旅遊從業員培訓基地）、`admin_community`（社區服務中心）。統一默認密碼 `admin123`，README 顯著標註僅演示。
5. **created_at 遷移**：`PRAGMA table_info` 缺欄則 `ALTER TABLE ADD COLUMN created_at TEXT`；既有行以遷移時刻 `datetime('now')` 回填；新行由創建函數寫入當前時間。init_db 幂等，舊庫/新庫/測試 tmp 庫均適用。
6. **secret_key**：`os.environ.get("SECRET_KEY", "dev-secret-key-change-me")`；README 警示生產必改。
7. **狀態操作語義**：publish 僅 draft→published；unpublish 僅 published→draft；set-status 接受四值白名單任意切換；非法值/非法流轉 → flash 錯誤不修改。
8. **模板結構**：`admin/templates/admin/` 下 base.html（角色感知導航：服務列表／賬號管理[僅 super]／登出）＋login/list/form/accounts/account_form；blueprint template_folder 與前台 templates/ 互不干擾。
9. **服務表單欄位**：title/school/date/category/location/desc/image/organizer/contact/capacity/fee/deadline/tags/agenda/longdesc；registered 默認 0；status 由操作控制不在表單。必填：title/school/date/category/location。
10. **前台入口**：index.html 導航加「管理後台」鏈接（/admin），其餘前台行為零改動。

## 測試策略

- 沿用現有 autouse fixture（tmp_path monkeypatch `models.DB`＋`init_db`），init_db 擴展後自動含 admins 種子。
- 新增 `tests/test_admin_auth.py`（登錄成功/失敗/停用/未登入重定向/登出失效/密碼哈希）、`tests/test_admin_services.py`（五欄列表/角色範圍/CRUD/發布鏈路/狀態白名單/越權 403）、`tests/test_admin_accounts.py`（super 建號/重複用戶名/停用會話失效/改绑機構/normal 403）、`tests/test_models_admin.py`（數據層機構過濾/非法狀態）。
- 登錄輔助 fixture：`client.post("/admin/login", data=...)` 封裝 super/normal 兩種角色。
- 回歸：既有 4 測試不動；全量 `python -m pytest -q` 綠；CI 無需改動。

## Risks / Trade-offs

- [演示默認密碼與缺省 secret key 洩露風險] → README 顯著標註僅供演示；生產部署必須改 SECRET_KEY 與默認密碼。
- [無 CSRF 防護] → _same-site session cookie（Flask 默認 Lax）緩解；demo 範圍接受，README 註明。
- [SQLite 並發寫衝突] → 單進程 demo 場景低風險；沿用現有短連接模式。
- [activities 加欄影響既有測試] → 幂等 ALTER＋回填，CI 全量 pytest 驗證綠基線。

## Migration Plan

1. 代碼合併後啟動即自動演進（init_db 幂等加欄＋建 admins 表＋種子賬號），無需手動遷移。
2. 回滾：還原代碼即可；新增欄/表對舊代碼無害（舊查詢不引用新欄）。
