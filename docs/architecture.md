# 架構簡述

- 單體 Flask：app.py 前台路由 → models.py SQLite 查詢 → Jinja2 模板；static/js 客戶端收藏。
- 數據：activities（17 內容欄＋created_at，init_db 幂等演進補欄回填）；admins（username UNIQUE/password_hash/role/school/is_active/created_at）；seed 9 筆 published＋5 賬號（Werkzeug 哈希）。
- 查詢：前台 query_activities(q,school,category)／get_activity(id) 僅見 published；管理端 list_activities_admin(school)/get_activity_admin(id) 含全部狀態，CRUD＋STATUSES 白名單。
- 權限（Stage 1 已落地）：Flask 簽名 session 存 admin_id，每請求查庫校驗 is_active（停用即時失效）；login_required/super_required 裝飾器；role super 全量、normal 僅本機構（越權 403）；通用登錄錯誤防枚舉。
- 結構分離（Stage 1 已落地）：前台 templates/＋後台 admin/ blueprint（url_prefix=/admin，獨立 templates/admin/）；secret_key 由 SECRET_KEY 環境變量提供（開發缺省值僅演示）。
- 測試：tests/test_app.py（前台基線 4）＋test_models_admin/test_admin_auth/test_admin_services/test_admin_accounts（後台 40）；共享 tests/conftest.py fixture；收藏持久化留 hotfix TDD。
- CI：ci.yml test(pytest)＋deploy-staging(main, hook secret)。