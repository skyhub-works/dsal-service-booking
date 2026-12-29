# Proposal

## Why

當前「澳門公共服務預約助手」只有面向市民的公開前台，服務/培訓/活動內容全部依賴種子數據寫死入庫，服務機構無法自行維護內容。Issue#1 要求建設後台管理系統，讓機構管理員自助管理服務內容，並由超級管理員統一管理賬號與全部服務。

## What Changes

- 新增管理員後台入口（`/admin`）與登錄頁，基於 Flask session 的身份驗證（登入/登出/未登入攔截）。
- 新增服務管理功能：創建、編輯、刪除、發布、取消發布、設置狀態；狀態集合為 `draft`（草稿）/`published`（已發布）/`ended`（已結束）/`cancelled`（已取消），取消發布＝回到 `draft`。
- 新增後台服務列表管理頁，含五欄：服務名稱、服務機構、服務時間、當前狀態、創建時間。
- 新增權限模型：`super`（超級管理員）可管理所有服務與管理員賬號；`normal`（普通管理員）只能管理自己負責機構的服務，越權操作返回 403。
- 新增管理員賬號管理（僅 super）：創建/編輯/停用普通管理員賬號並绑定機構。
- 數據層：新增 `admins` 表（用戶名、Werkzeug 密碼哈希、角色、所屬機構、啟用狀態）；`activities` 表新增 `created_at` 欄；初始化種子賬號（superadmin＋每機構 1 個普通管理員，共 5 個，默認密碼寫入 README）。
- 項目結構分離：後台以獨立 Flask blueprint（`admin/`）＋獨立模板目錄實現，前台路由與模板保持行為不變。
- 更新 README：後台入口、默認賬號、權限說明與新目錄結構。
- 前台用戶端行為不變：仍只顯示 `published` 服務；既有 4 個 pytest 測試保持綠。

## Capabilities

### New Capabilities

- `admin-auth`: 管理員身份驗證——登錄/登出、session 會話、未登入訪問後台的攔截與重定向、登錄失敗反饋。
- `service-admin`: 後台服務管理——服務 CRUD、發布/取消發布/四狀態流轉、五欄列表頁、super/normal 的機構範圍權限（normal 越權 403）。
- `admin-accounts`: 管理員賬號管理——super 創建/編輯/停用管理員賬號、角色與機構绑定、賬號列表；normal 無權訪問。

### Modified Capabilities

（無——項目尚無既有規格，前台公開查詢行為不變。）

## Impact

- **代碼**：`app.py`（掛載 blueprint、secret key）、`models.py`（admins 表、created_at 欄、管理查詢/寫入函數）、新增 `admin/` 包（路由、鑑權裝飾器、模板）、`templates/` 前台模板不變。
- **數據**：SQLite `data.db` 新增 `admins` 表；`activities` 新增 `created_at`（既有行回填）；種子賬號 5 個。
- **依賴**：無新增第三方依賴（Flask session 與 Werkzeug 密碼哈希均為現有依賴自帶）。
- **測試/CI**：新增後台測試（登錄/鑑權/CRUD/狀態/權限 403/賬號管理）；`.github/workflows/ci.yml` pytest 流程保持可用。
- **文檔**：README.md 更新；docs/architecture.md 的 Stage 1 方向落地。
- **非目標**：收藏持久化缺陷（Issue#2）、列表卡片徽章/剩餘名額（Issue#3）、前台用戶註冊/報名流程、CD 演示。