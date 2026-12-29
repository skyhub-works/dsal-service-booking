# Verification Report: admin-backend

- 分支：feature/admin-backend；審查範圍 0536f34..5edafed（12 commits）＋Verify 修復 af7c32d、55bc14d（最終 HEAD 55bc14d）
- 設計：docs/openspec/changes/admin-backend/design.md；規格：specs/{admin-auth,service-admin,admin-accounts}/spec.md
- 執行配置：executing-plans＋tdd＋standard；ledger：.superpowers/sdd/2026-12-29-admin-backend/progress.md

## Summary

| 維度 | 結果 |
|---|---|
| Completeness | 13/13 任務勾選；15/15 ADDED 需求有實現（無 REMOVED/RENAMED） |
| Correctness | 15/15 需求映射到代碼與測試；29/29 場景覆蓋（含 Verify 補齊 2 個） |
| Coherence | 設計 6 項高層決策與實現級細節全部遵循；代碼模式與前台既有約定一致 |

## 檢查結果

<!-- comet-check-results -->

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| 全量測試 .\\.venv\\Scripts\\python.exe -m pytest -q（cwd: d:\\my_code\\Qoder\\Lesson_demo\\dsal-service-booking，HEAD 55bc14d） | passed | 復驗重跑（Archive 提案補目標後 reverify，代碼未變 HEAD 55bc14d）：46 passed in 25.13s（前台 4＋後台 42），exit 0；含 Verify 修復守衛測試 test_super_cannot_disable_super_account（RED→GREEN）與 2 個場景覆蓋補齊測試；Build 階段各任務日誌 .superpowers/sdd/2026-12-29-admin-backend/task-*-tests.log |
| 瀏覽器主鏈路集成驗證（http://127.0.0.1:5001，Browser 子代理） | passed | 10/10 步通過（superadmin 登錄→創建草稿→發布→前台可見→取消發布→前台隱藏→normal 僅本機構且無賬號管理→刪除清理）；截圖 evidence/admin_01_home.png .. admin_10_cleanup.png；其後 commits af7c32d/55bc14d 僅觸及賬號停用守衛與測試，不影響主鏈路，守衛由新 pytest 測試覆蓋；本輪復驗代碼未變（HEAD 55bc14d），證據沿用 |
| 獨立最終集成審查（CodeReview 子代理，整分支 0536f34..5edafed，review_mode=standard） | passed | 0 Critical／1 Important／2 Minor；Review Focus 5 項全部通過；Important（super 自我停用鎖死）已修復 af7c32d 並復驗（suite 44/44，後 46/46）；2 Minor 延遲記錄於 ledger 與報告；審查包 review-0536f34..5edafed.diff |
| 規格一致性驗證（15 ADDED 需求／29 場景→實現→測試映射） | passed | 15/15 需求有實現與測試；29/29 場景覆蓋（Verify 補齊未登入 POST 管理操作、normal GET 他機構編輯頁 2 個純測試，commit 55bc14d）；映射表見 docs/superpowers/reports/2026-12-29-admin-backend-verify.md |
| 前台零回歸核對（既有 4 測試＋query_activities/get_activity 簽名與 SQL） | passed | tests/test_app.py 未改且綠；前台查詢簽名與 SQL 未動；detail.html 除零保護與 index.html /admin 入口為 ledger Ruling 批准的最小改動 |

<!-- /comet-check-results -->

## 需求→實現→測試映射

### admin-auth（4 需求／7 場景）
| 需求 | 實現 | 測試 |
|---|---|---|
| 管理員登錄 | admin/auth.py login（session.clear＋admin_id；通用錯誤） | test_login_success_redirects_to_admin／test_login_wrong_password_generic_error／test_login_unknown_username_same_error／test_login_disabled_account_rejected |
| 未登入攔截 | login_required 裝飾器（全部後台路由） | test_admin_requires_login／test_services_requires_login／test_unauthenticated_post_management_redirects（Verify 補） |
| 管理員登出 | logout POST＋session.clear | test_logout_invalidates_session |
| 密碼安全存儲 | werkzeug generate_password_hash（種子與建號） | test_admins_seeded_with_hash |

### service-admin（7 需求／15 場景）
| 需求 | 實現 | 測試 |
|---|---|---|
| 後台服務列表頁 | views.services＋services.html 五欄 | test_super_sees_all_services_with_five_columns／test_normal_sees_only_own_school |
| 創建服務 | service_new（draft＋created_at；normal 強制本機構） | test_super_create_service_draft_hidden_from_frontend／test_create_missing_title_rejected／test_normal_create_other_school_forbidden |
| 編輯服務 | service_edit（歸屬檢查 GET/POST） | test_normal_edit_own_school_ok／test_normal_edit_other_school_forbidden |
| 刪除服務 | delete POST＋模板 confirm | test_super_delete_removes_row／test_normal_delete_other_school_forbidden |
| 發布與取消發布 | publish/unpublish（draft↔published 流轉校驗） | test_publish_unpublish_lifecycle（前台可見＋詳情 404）／test_draft_unpublish_rejected |
| 設置狀態 | status POST＋models.STATUSES 白名單 | test_set_status_ended_hides_frontend／test_invalid_status_rejected／test_set_activity_status_rejects_invalid |
| 機構範圍權限 | _get_owned_activity＋school 強制（越權 403） | test_normal_get_edit_other_school_forbidden（Verify 補）／super 跨機構見上兩行 |

### admin-accounts（4 需求／7 場景）
| 需求 | 實現 | 測試 |
|---|---|---|
| 賬號管理僅限 super | super_required 裝飾器 | test_super_accounts_list_has_seeds／test_normal_accounts_forbidden |
| 創建管理員賬號 | account_new（角色固定 normal；username UNIQUE） | test_super_create_account_scoped_login／test_duplicate_username_rejected／test_create_admin_duplicate_username_rejected |
| 編輯與停用賬號 | account_edit（改绑/停用；每請求查庫 is_active） | test_disable_via_edit_invalidates_existing_session／test_disabled_account_session_invalidated／test_rebind_school_changes_scope |
| 種子默認賬號 | ADMIN_SEED（superadmin＋4 機構管理員，哈希） | test_admins_seeded_with_hash＋README 默認賬號實登核對（Task 5.1） |

數據層演進（created_at 幂等遷移＋admins 表）：test_created_at_column_exists_and_backfilled／test_init_db_idempotent／test_list_activities_admin_filters_school_and_includes_draft／test_create_activity_defaults／test_admin_crud_roundtrip／test_update_activity_and_status／test_delete_activity_removes_row。

## 獨立最終集成審查（唯一一次，CodeReview 子代理）

- 結論：0 Critical／1 Important／2 Minor；Review Focus 5 項全部通過；SQL 注入/XSS/會話/元組契約/前台零回歸/零新依賴逐項確認無問題。
- Important #1（唯一 super 可自我停用→後台永久鎖死）：已修復 af7c32d——account_edit 守衛「super 賬號 is_active=0 一律拒絕」；test_super_cannot_disable_super_account RED→GREEN，suite 44/44。
- Minor（延遲，不阻塞）：① 寫入路徑 school/category 缺服務端白名單（僅 super 偽造請求可觸發孤兒服務；normal 偽造已 403）；② 登錄短路計時側信道（demo 無登錄限流，增量風險低）。
- 擱置項裁決（Final Rulings，詳見 ledger）：TOCTOU 流轉/init_db 並發競態（design 已接受單進程 demo 低風險）；_conn() 不顯式關閉（沿用前台既有模式）；capacity 靜默歸 0（Task 3.3 Ruling）；每請求最多 3 次查庫（demo 規模）；默認密碼/缺省 SECRET_KEY/無 CSRF/CDN 無 SRI（設計批准 Demo 取舍＋README 警示）。

## 已接受偏差

1. capacity 非法/空值靜默歸 0（Task 3.3 Ruling）；detail.html 除零保護為超範圍最小缺陷修復（Ruling 批准，前台種子行為不變）。
2. 列表路由掛 /admin/（endpoint admin.services），spec 未固定 URL；README 入口 /admin 一致。
3. 上述 2 條 Deferred minors 與 6 條 Final Rulings（ledger 完整記錄）。

## 證據

- 全量測試：46 passed（前台 4＋後台 42；Verify 最終 run，HEAD 55bc14d）；每任務 TDD RED→GREEN 日誌見 .superpowers/sdd/2026-12-29-admin-backend/task-*-tests.log。
- 瀏覽器主鏈路：10/10 步通過，截圖 evidence/admin_01_home.png .. admin_10_cleanup.png（superadmin 登錄→創建草稿→發布→前台可見→取消發布→前台隱藏→normal 僅本機構且無賬號管理→刪除清理）。其後 commits（af7c32d/55bc14d）僅觸及賬號停用守衛與測試，不影響主鏈路；守衛由新測試覆蓋。
- 前台零回歸：tests/test_app.py 4 測試未改且綠；query_activities/get_activity 簽名與 SQL 未動。
- 審查包：.superpowers/sdd/2026-12-29-admin-backend/review-0536f34..5edafed.diff。

## 結論

無 CRITICAL/WARNING 遺留；2 條 SUGGESTION 級 Minor 延遲處理。15/15 需求、29/29 場景、13/13 任務驗證通過，獨立審查 Important 已修復並復驗。Ready for archive。