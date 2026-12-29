# Tasks

## 1. 數據層演進（models.py）

- [x] 1.1 activities 表幂等加 created_at 欄（PRAGMA 檢測＋ALTER＋既有行回填），驗證：既有 4 個 pytest 保持綠，新庫初始化後含 created_at <!-- comet-task:57ccf1b9-1f2b-44c3-8bb5-61f82c520849 -->
- [x] 1.2 新增 admins 表（username UNIQUE/password_hash/role/school/is_active/created_at）與種子賬號（superadmin＋4 機構管理員，Werkzeug 哈希），驗證：新增測試斷言初始化後 5 賬號可查且密碼為哈希 <!-- comet-task:45543dd4-b793-4f39-93b2-ac1e57e2be9f -->
- [x] 1.3 新增管理端數據函數：admin 查詢/創建/更新/停用、服務列表（可按機構過濾、含全部狀態、帶 created_at）、服務創建/更新/刪除/狀態更新（狀態白名單），驗證：models 層單元測試覆蓋機構過濾與非法狀態拒絕 <!-- comet-task:247179f1-497d-4e4c-acb4-a2b075f658e9 -->

## 2. 認證與後台骨架（admin/ 包）

- [x] 2.1 創建 admin/ 包與 blueprint（url_prefix=/admin），app.py 設 secret_key 並註冊；前台路由不動，驗證：既有 4 測試綠＋/admin 可訪問 <!-- comet-task:d1056de7-2525-47a1-9d34-8d6d0f1e2e9a -->
- [x] 2.2 實現登錄/登出（session 存 admin_id、每請求校驗賬號啟用）與 login_required/super_required 裝飾器＋登錄頁模板，驗證：登錄成功/失敗/停用賬號/未登入重定向/登出失效測試全綠 <!-- comet-task:8ede404e-bc07-4025-b03a-e272ea41bc38 -->
- [x] 2.3 前台入口頁導航加「管理後台」鏈接（僅入口，不改其他行為），驗證：首頁 200 且含 /admin 鏈接，既有測試綠 <!-- comet-task:a2c01535-f6f4-43cf-85f9-34c44d633628 -->

## 3. 服務管理（CRUD＋狀態＋列表）

- [x] 3.1 後台服務列表頁：五欄（名稱/機構/時間/狀態/創建時間），super 全量、normal 僅本機構，驗證：兩種角色的列表範圍測試綠 <!-- comet-task:51f928b6-8e07-47f5-abe1-f4486d3b27a0 -->
- [x] 3.2 服務創建/編輯表單頁與提交（必填校驗；normal 強制本機構、越權 403），驗證：創建草稿/缺必填/越權創建/編輯/越權編輯測試綠 <!-- comet-task:5ecce39e-48b0-4c89-ab89-e85b48e53d01 -->
- [x] 3.3 發布/取消發布/設置狀態/刪除操作（POST＋confirm；白名單校驗；越權 403），驗證：發布後前台可見、取消發布後前台 404、ended 隱藏、非法狀態拒絕、越權刪除 403 測試綠 <!-- comet-task:9d511595-5b29-45c5-92f9-608fedc823ed -->

## 4. 賬號管理（僅 super）

- [x] 4.1 賬號列表＋創建賬號（用戶名唯一、角色 normal、绑定機構）＋編輯機構/停用，normal 訪問 403，驗證：super 建號後可登錄且僅管本機構、重複用戶名拒絕、停用後會話失效、normal 403 測試綠 <!-- comet-task:c58c63a5-af5b-4ff0-a8ad-76585f15b8e5 -->
- [x] 4.2 後台導航整合（服務列表/賬號管理入口按角色顯示、登出按鈕），驗證：super 與 normal 導航差異測試綠 <!-- comet-task:4e00e998-3a13-4e52-aa89-3b734fc9fd98 -->

## 5. 文檔與集成驗證

- [x] 5.1 更新 README（後台入口、默認賬號表、權限說明、新目錄結構、SECRET_KEY 生產警示）與 docs/architecture.md 落地說明，驗證：文檔記載的默認賬號可實際登錄 <!-- comet-task:052e9bb1-e896-434d-8920-de7320a065ae -->
- [x] 5.2 全量集成驗證：python -m pytest -q 全綠（既有 4＋新增後台測試）；本地啟動後瀏覽器走通「登錄→建服務→發布→前台可見→取消發布→前台隱藏」主鏈路 <!-- comet-task:29bda7b3-96c3-4e25-bc36-0c8a04921f3a -->

## Workflow follow-up

- Verify 階段完成唯一一次最終集成審查（review_mode: standard）。
- 審查通過後歸檔 change，按用戶選定方式交付（local/push/pr）。