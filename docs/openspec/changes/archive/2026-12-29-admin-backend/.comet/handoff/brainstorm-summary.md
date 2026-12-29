# Brainstorm Summary — admin-backend

狀態：候選方案已對照源碼驗證；核心決策沿用 Open 已批准 design.md，本輪僅深化實現級細節，無行為/範圍變化，無 Spec Patch。

## 已確認（Open 批准，用戶 AskUserQuestion 記錄）

- 四狀態 draft/published/ended/cancelled；取消發布＝published→draft；前台僅見 published。
- 種子 5 賬號（superadmin＋4 機構管理員），Werkzeug 哈希，默認密碼寫 README。
- current 工作區 @ feature/admin-backend；normal 越權一律 403。
- Flask session＋Werkzeug 哈希（零新依賴）；admin/ blueprint 前后台分離；init_db 幂等演進。

## 本輪深化（實現級決策，均為已批准方案內的細化）

1. **會話失效路徑**：session 僅存 admin_id；`login_required` 每次請求按 id 查庫，賬號不存在或 is_active=0 一律視為未登入（重定向登錄頁）。滿足「停用後既有會話失效」場景，無需服務端 session 存儲。
2. **登錄失敗路徑**：用戶名不存在與密碼錯誤返回同一通用錯誤提示（不洩露賬號存在性）；停用賬號同樣拒絕。密碼比對用 check_password_hash。
3. **normal 範圍強制**：列表查詢帶 school 過濾；編輯/刪除/狀態操作先取目標行，school≠本人機構 → abort(403)；創建時 normal 的 school 以 session 為準，表單提交他機構 → 403（與 spec 場景一致）。super 不受限。
4. **種子賬號命名**：superadmin；admin_job（勞工事務局就業中心）、admin_train（職業培訓中心）、admin_tour（旅遊從業員培訓基地）、admin_community（社區服務中心）。統一默認密碼 `admin123`（README 顯著標註僅演示）。
5. **created_at 遷移**：PRAGMA table_info 缺欄則 ALTER TABLE ADD COLUMN created_at TEXT；既有行以遷移時刻 datetime('now') 回填；新行由創建函數寫入當前時間。init_db 幂等，舊庫/新庫/測試 tmp 庫均適用。
6. **secret_key**：`os.environ.get("SECRET_KEY", "dev-secret-key-change-me")`；README 警示生產必改。
7. **狀態操作語義**：publish 僅允許 draft→published；unpublish 僅允許 published→draft；set-status 接受四值白名單任意切換；非法值/非法流轉 → flash 錯誤不修改。
8. **模板結構**：admin/templates/admin/ 下 base.html（角色感知導航：服務列表/賬號管理[僅 super]/登出）＋login/list/form/accounts/account_form。blueprint template_folder 與前台 templates/ 互不干擾。
9. **服務表單欄位**：title/school/date/category/location/desc/image/organizer/contact/capacity/fee/deadline/tags/agenda/longdesc；registered 默認 0；status 由操作控制不在表單。必填：title/school/date/category/location。
10. **前台入口**：index.html 導航加「管理後台」鏈接（/admin），其餘前台行為零改動。

## 測試策略

- 沿用現有 autouse fixture（tmp_path monkeypatch models.DB＋init_db），init_db 擴展後自動含 admins 種子。
- 新增 tests/test_admin_auth.py（登錄成功/失敗/停用/未登入重定向/登出失效/密碼哈希）、tests/test_admin_services.py（五欄列表/角色範圍/CRUD/發布鏈路/狀態白名單/越權 403）、tests/test_admin_accounts.py（super 建號/重複用戶名/停用會話失效/改绑機構/normal 403）、tests/test_models_admin.py（數據層機構過濾/非法狀態）。
- 登錄輔助 fixture：client.post("/admin/login", data=...) 封裝 super/normal 兩種角色。
- 回歸：既有 4 測試不動；全量 `python -m pytest -q` 綠；CI 無需改動。

## 風險與緩解（沿用已批准 design.md）

- 演示密碼/缺省 secret key → README 警示；無 CSRF token → SameSite=Lax 緩解，demo 接受；SQLite 並發 → 單進程低風險；加欄回歸 → 幂等遷移＋全量測試。

## 結論

方案與 Open 批准內容一致，無新增取捨或範圍變化；可提交正式設計確認。