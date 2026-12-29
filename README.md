# 澳門公共服務預約助手（Public Service Booking Hub）

面向澳門市民的公共服務/培訓/活動預約信息平台・DSAL 三天分段課 Demo 基線（輕換皮自 campus seed）。脫敏演示數據。

## 現有功能（用戶端）
- 服務列表（卡片式、現代UI、響應式 Web）。
- 關鍵詞搜索（標題/描述）。
- 機構／類型篩選。
- 服務詳情頁。
- 收藏（**已知缺陷 BUG-01：僅存內存、刷新後丟失**，見 Issue#2）。
- **後台管理尚未建設**＝Stage 1 需求（Issue#1）。

## 技術棧
Flask＋SQLite＋Jinja2＋Tailwind(CDN)＋原生 JS；pytest；GitHub Actions CI；Render staging（待接）。

## 目錄
```
app.py            # 路由 / 與 /activity/<id>
models.py         # schema＋seed＋query/get
templates/        # index.html / detail.html
static/js/app.js  # 收藏（內存・缺陷）
tests/test_app.py # 綠基線
.github/workflows/ci.yml
docs/             # architecture＋issues
```

## 本地運行
```
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q     # 4 passed
python app.py           # http://127.0.0.1:5001
```

## 已知問題／任務
- Issue#1：新增後台管理（Stage 1 Comet 需求）。
- Issue#2：收藏刷新丟失（hotfix）。

## 分支
main＝基線；Stage 1 開 feature branch 跑 Comet，push→PR→merge→CI/CD。