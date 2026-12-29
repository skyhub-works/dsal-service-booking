# favorites-persistence 验收报告（hotfix / light）

- 日期：2026-12-29
- 分支：`fix/favorites-persistence`，base `a846d08`，实现提交 `4480deb`
- 配置：buildMode=direct，tddMode=direct，reviewMode=off，verifyMode=light
- 关联缺陷：`docs/issues/issue-2-favorites-lost.md`（BUG-01 收藏刷新后丢失）

## 验收结论

**通过（pass）**。根因（`app.js` 收藏仅存内存 `Set`，刷新即丢）已消除：收藏状态持久化到 localStorage（键 `dsal_favs`），初始化还原、点击后保存；存储不可用/数据损坏静默降级为内存态，不抛错。

## 改动范围核对

`git diff --stat a846d08..4480deb`：仅 2 个交付文件（`static/js/app.js` +21/-2、`tests/test_favorites.py` +35），与已批准 proposal 范围一致，未超 hotfix 4 文件阈值，无接口/架构变更，零新依赖。交付文件无未提交漂移。

## 任务完成

tasks.md 3/3 勾选（Runtime task-complete 记录）：
1. 1.1 复现缺陷＋契约回归 RED（2 failed，失败原因正确：app.js 无 localStorage）
2. 2.1 localStorage 持久化 GREEN（2 passed）＋全量 pytest 绿＋commit 关联 Issue#2
3. 3.1 Browser 刷新链路复验＋根因消除确认

## 验收场景核对（delta spec：收藏状态持久化，4 场景）

| 场景 | 结论 | 证据 |
|------|------|------|
| 收藏后刷新保留 | 通过 | Browser 步骤 1/2/4：首页收藏→刷新仍在；详情页刷新仍在（localStorage `dsal_favs=["1"]`）；截图 evidence/fav_01/02/04 |
| 取消收藏后刷新保留 | 通过 | Browser 步骤 3/6：取消→刷新仍取消（`dsal_favs=[]`）；截图 fav_03/06 |
| 首页与详情页状态一致 | 通过 | Browser 步骤 3/5/6：跨页同键读写，收藏/取消双向同步；截图 fav_03/05/06 |
| 存储不可用时降级 | 通过 | 代码核验：loadFavs/saveFavs 均 try/catch；`Array.isArray`＋字符串过滤，损坏 JSON 走 catch 重置为空 Set；保存失败保留内存态（app.js L3-17） |

## 测试证据

- 契约回归 RED→GREEN：修复前 `pytest tests/test_favorites.py -q` 2 failed（t11-red.log）；修复后 2 passed（t21-green.log）。测试断言真实交付物（GET /static/js/app.js 的持久化契约），防止回退为纯内存 Set。
- 全量回归（Build）：48 passed in 26.42s（t21-suite.log）。
- 全量回归（Verify 新鲜重跑，HEAD 4480deb）：`.\.venv\Scripts\python.exe -m pytest -q` → **48 passed in 20.09s，exit 0**（verify-suite.log）。前台＋后台零回归。
- 浏览器真实刷新链路：6/6 步通过，全程 0 个 JS error（Browser 子代理，http://127.0.0.1:5001）。

## 审查结论

reviewMode=off（hotfix 默认配置，Open 已批准）：跳过独立集成审查。原因：2 文件小范围缺陷修复、无接口/架构变更、契约回归 RED→GREEN＋全量 48 passed＋浏览器行为复验已覆盖全部验收场景。

## 安全与一致性

- 零新依赖；不改后端与模板；收藏 id 仅用于 Set 成员判断与 textContent/class 切换，无 innerHTML 注入面。
- 实现与 delta spec、design.md（localStorage 键 dsal_favs、JSON 数组、降级策略）一致；render 原有 UI 行为原样保留。

## 已接受偏差

- 项目测试栈为纯 pytest（无 JS runner），回归测试采用持久化契约守卫＋Browser 真实刷新行为验证补足（proposal 已批准该策略）。

## 检查结果

<!-- comet-check-results -->

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| 全量測試新鲜重跑 .\\.venv\\Scripts\\python.exe -m pytest -q（Verify，HEAD 4480deb） | passed | 48 passed in 20.09s，exit 0，前台＋後台零回歸；日誌 .superpowers/sdd/favorites-hotfix/verify-suite.log |
| 持久化契約回歸 RED→GREEN（pytest tests/test_favorites.py -q） | passed | 修復前 2 failed（失敗原因正確，t11-red.log）；修復後 2 passed（t21-green.log）；HEAD 未變證據仍有效，本輪全量重跑再次覆蓋（48 passed 含該 2 項） |
| 瀏覽器刷新鏈路復驗（http://127.0.0.1:5001，Browser 子代理） | passed | 6/6 步通過：收藏→刷新仍在；取消→刷新仍取消；跨頁一致；localStorage dsal_favs=["1"]/[]；0 JS error；截圖 evidence/fav_01..06。代碼自該驗證後無變化（HEAD 4480deb），證據復用有效 |
| spec 一致性與改動範圍核對（light） | passed | delta spec 4 場景全部核對通過（3 個行為場景由 Browser 證據覆蓋，降級場景由 app.js L3-17 try/catch＋類型過濾代碼核驗）；diff a846d08..4480deb 僅 2 交付文件，與批准範圍一致，零新依賴 |
| 獨立集成審查 | not-run | reviewMode=off（hotfix 默認配置，Open 已批准）：2 文件小範圍缺陷修復，無接口/架構變更，契約回歸＋全量測試＋瀏覽器行為復驗已覆蓋全部驗收場景 |

<!-- /comet-check-results -->