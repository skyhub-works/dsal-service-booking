# 澳門公共服務預約助手（Public Service Booking Hub）

面向澳門市民的公共服務/培訓/活動預約信息平台・DSAL 三天分段課 Demo 基線（輕換皮自 campus seed）。脫敏演示數據。

## 現有功能（用戶端）
- 服務列表（卡片式、現代UI、響應式 Web）。
- 關鍵詞搜索（標題/描述）。
- 機構／類型篩選。
- 服務詳情頁（議程／名額進度／報名截止／同類型推薦）。
- 收藏（**已知缺陷 BUG-01：僅存內存、刷新後丟失**，見 Issue#2）。
- 導航「管理後台」入口（/admin）。
- **列表卡片狀態徽章／剩餘名額尚未顯示**＝Demo 1 tweak 單 change 輕調整（Issue#3）。

## 後台管理（Issue#1 已落地）
- 入口：`http://127.0.0.1:5001/admin`（未登入自動重定向登錄頁）。
- 服務管理：創建／編輯／刪除／發布／取消發布／設置狀態；列表五欄（服務名稱／服務機構／服務時間／當前狀態／創建時間）。
- 狀態機：`draft`（草稿）→ `published`（已發布）可互轉；`ended`（已結束）／`cancelled`（已取消）可任意設置；前台僅顯示 published。
- 權限：超級管理員（super）管理全部服務與管理員賬號；機構管理員（normal）僅能管理自己機構的服務，越權一律 HTTP 403；停用賬號即時失效（既有登入下一請求即被登出）；超級管理員賬號不可停用（防後台鎖死）。

### 默認賬號（僅演示，生產必改）
| 用戶名 | 角色 | 負責機構 |
|---|---|---|
| superadmin | 超級管理員 | 全部機構 |
| admin_job | 機構管理員 | 勞工事務局就業中心 |
| admin_train | 機構管理員 | 職業培訓中心 |
| admin_tour | 機構管理員 | 旅遊從業員培訓基地 |
| admin_community | 機構管理員 | 社區服務中心 |

統一默認密碼：`admin123`。**僅供演示；生產環境必須修改密碼並設置 `SECRET_KEY` 環境變量**（缺省開發值 `dev-secret-key-change-me` 不可用於生產）。密碼以 Werkzeug 哈希存儲，不存明文。

## 技術棧
Flask＋SQLite＋Jinja2＋Tailwind(CDN)＋原生 JS；pytest；GitHub Actions CI（保留）；**CD 不演示**——以本地 IDE 啟動对照 staging。

## 目錄
```
app.py            # 前台路由 / 與 /activity/<id>；掛載 admin blueprint
models.py         # schema＋seed＋前台查詢＋管理端數據函數（admins/activities.created_at）
admin/            # 後台管理端（blueprint，url_prefix=/admin）
  __init__.py     # blueprint 定義
  auth.py         # 登錄/登出路由＋current_admin＋login_required/super_required
  views.py        # 服務列表/表單/發布流轉/賬號管理路由
  templates/admin/  # base/login/services/service_form/accounts/account_form
templates/        # 前台 index.html / detail.html（與後台模板分離）
static/js/app.js  # 收藏（內存・缺陷）
tests/            # test_app（前台基線）＋test_models_admin/test_admin_auth/
                  #   test_admin_services/test_admin_accounts（後台）
.github/workflows/ci.yml
docs/             # architecture＋issues＋openspec＋superpowers
evidence/         # 基线截图（reskin_home / reskin_detail）
```

## 本地運行
```
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q     # 46 passed（前台 4＋後台 42）
python app.py           # http://127.0.0.1:5001（後台 /admin）
```

## 工單（三張，貫穿 Demo 1）
- Issue#1（REQ-01）：新增後台管理＝五階段完整功能開發（Open→Design→Build→Verify→Archive）。
- Issue#2（BUG-01）：收藏刷新丟失＝hotfix 預設（紅→綠＋回歸）。
- Issue#3（TWEAK-01）：列表卡片狀態徽章＋剩餘名額＝tweak 預設（單 change 輕調整）。

## 演示計劃
- **Demo 1（預構建＋對照講解）**：clone 本 seed 派生 class repo → Issue#1 五階段 → Issue#2 hotfix → Issue#3 tweak；CI 保留、CD 以本地啟動对照；SOP 供復現。
- **Demo 2（現場 live，30–45min）**：從零 comet init→五階段→測試綠→歸檔，構建迷你服務預約查詢站（本地可運行）。

## 分支
main＝基線；Demo 1 各段開 feature/fix/tweak branch 跑 Comet，push→PR→merge→CI。
