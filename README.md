# 澳門公共服務預約助手（Public Service Booking Hub）

面向澳門市民的公共服務/培訓/活動預約信息平台・DSAL 三天分段課 Demo 基線（輕換皮自 campus seed）。脫敏演示數據。

## 現有功能（用戶端）
- 服務列表（卡片式、現代UI、響應式 Web）。
- 關鍵詞搜索（標題/描述）。
- 機構／類型篩選。
- 服務詳情頁（議程／名額進度／報名截止／同類型推薦）。
- 收藏（**已知缺陷 BUG-01：僅存內存、刷新後丟失**，見 Issue#2）。
- **後台管理尚未建設**＝Demo 1 完整功能開發需求（Issue#1）。
- **列表卡片狀態徽章／剩餘名額尚未顯示**＝Demo 1 tweak 單 change 輕調整（Issue#3）。

## 技術棧
Flask＋SQLite＋Jinja2＋Tailwind(CDN)＋原生 JS；pytest；GitHub Actions CI（保留）；**CD 不演示**——以本地 IDE 啟動对照 staging。

## 目錄
```
app.py            # 路由 / 與 /activity/<id>
models.py         # schema＋seed＋query/get（域映射：activities＝服務項目；school＝服務機構）
templates/        # index.html / detail.html
static/js/app.js  # 收藏（內存・缺陷）
tests/test_app.py # 綠基線（4 passed）
.github/workflows/ci.yml
docs/             # architecture＋issues
evidence/         # 基线截图（reskin_home / reskin_detail）
```

## 本地運行
```
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q     # 4 passed
python app.py           # http://127.0.0.1:5001
```

## 工單（三張，貫穿 Demo 1）
- Issue#1（REQ-01）：新增後台管理＝五階段完整功能開發（Open→Design→Build→Verify→Archive）。
- Issue#2（BUG-01）：收藏刷新丟失＝hotfix 預設（紅→綠＋回歸）。
- Issue#3（TWEAK-01）：列表卡片狀態徽章＋剩餘名額＝tweak 預設（單 change 輕調整）。

## 演示計劃
- **Demo 1（預構建＋對照講解）**：clone 本 seed 派生 class repo → Issue#1 五階段 → Issue#2 hotfix → Issue#3 tweak；CI 保留、CD 以本地啟動对照；SOP 供 Kyson 復現。
- **Demo 2（現場 live，30–45min）**：從零 comet init→五階段→測試綠→歸檔，構建迷你服務預約查詢站（本地可運行）。

## 分支
main＝基線；Demo 1 各段開 feature/fix/tweak branch 跑 Comet，push→PR→merge→CI。