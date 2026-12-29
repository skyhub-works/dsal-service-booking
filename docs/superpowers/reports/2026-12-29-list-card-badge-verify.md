# 验收报告：list-card-badge

- **日期**：2026-12-29
- **预设**：tweak（verifyMode=light，reviewMode=off）
- **分支**：tweak/list-card-badge（base 9440cae）
- **实现提交**：67ee3cb（3 files，+62/−2，Closes #3）
- **结论**：**pass**

## 改动范围核对

`git diff 9440cae..HEAD --stat` 恰为 3 个交付文件，与批准范围一致，无未提交漂移：

| 文件 | 改动 |
| --- | --- |
| models.py | query_activities SELECT 尾部追加 capacity,registered（+1/−1，既有索引不变） |
| templates/index.html | 卡片 Jinja 派生三态徽章＋剩余名额文本（+12/−1） |
| tests/test_list_cards.py | 新增展示断言 5 例（+49） |

仅展示层：未改 app.py、status 白名单、业务规则；零新依赖。Comet 项目配置未混入提交。

## 任务完成

tasks.md 3/3 完成（1.1 展示断言 RED＋query 栏位；1.2 徽章实现＋全量绿＋commit Closes #3；1.3 Browser 复验）。

## Delta spec 场景证据（specs/list-display/spec.md，1 Requirement 4 Scenario）

| 场景 | 实现证据 | 测试证据 |
| --- | --- | --- |
| 报名中卡片（200/156→剩 44>20） | index.html else 分支「報名中」（emerald） | test_open_for_registration_badge：報名中＋剩餘 44 個名額 |
| 即将满额卡片（40/38→剩 2≤4） | elif remaining <= r[8]*0.1「即將滿額」（amber） | test_almost_full_badge：即將滿額＋剩餘 2 個名額 |
| 已满卡片（registered≥capacity→0 不负） | remaining=[r[8]-r[9],0]\|max；if remaining<=0「已滿」（rose） | test_full_badge_no_negative：registered=250>200→已滿＋剩餘 0＋无「剩餘 -」 |
| 既有展示零回归 | SELECT 尾部追加，detail.html 关联卡片 r[0..3]/r[7] 索引不变 | test_detail_related_cards_unchanged＋test_badge_survives_search_filter＋全量 53 passed＋Browser 零回归确认 |

## 测试证据

- **TDD RED→GREEN**：新测试先对当前代码运行 4 failed（徽章缺失，预期失败）＋1 passed（零回归基线）→ 实现后 5 passed in 1.89s（red-run.log）
- **全量 pytest（Build）**：53 passed in 21.51s（green-suite.log）
- **全量 pytest（Verify 新鲜重跑）**：53 passed in 21.02s，exit 0（verify-suite.log）
- **Browser 复验**：首页 9 卡片徽章＋剩余名额全覆盖（颜色实测 emerald/amber）；搜索「機器人」与筛选「職業培訓」后徽章保留；详情页关联卡片零回归；0 JS error；截图 evidence/badge_01..04b.png

## 审查结论

reviewMode=off（tweak 预设）：改动仅展示层 3 文件，由 TDD 展示断言＋全量回归＋Browser 复验覆盖，未派独立集成审查。

## 已接受偏差

- 种子数据无「已滿」样本：该态由测试内构造（registered=250）覆盖，Browser 仅验证两态——design.md 已声明此取舍。
- badge_04.png 整页拼接截图底部有拼接伪影（截图工具问题，非页面缺陷），已补真实视口截图 badge_04b.png 存证。

<!-- comet-check-results -->

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| 全量 pytest 新鮮重跑 | passed | Verify 阶段新鲜执行 .venv pytest -q：53 passed in 21.02s，exit 0（verify-suite.log） |
| 展示斷言 TDD RED→GREEN | passed | 4 failed（徽章缺失）→5 passed in 1.89s；失败原因均为功能缺失而非测试错误（red-run.log） |
| Browser 復驗 | passed | 9 卡片徽章＋剩餘名額；搜索/篩選保留；詳情頁關聯卡片零回歸；0 JS error（evidence/badge_01..04b.png） |
| Delta spec 一致性 | passed | 1 Requirement 4 Scenario 全部有实现与测试证据；仅展示层派生，业务规则未变；git diff 恰 3 文件无漂移 |
| 獨立集成審查 | not-run | tweak 预设 reviewMode=off：展示层 3 文件小改动，由 TDD＋全量回归＋Browser 复验覆盖 |

<!-- /comet-check-results -->