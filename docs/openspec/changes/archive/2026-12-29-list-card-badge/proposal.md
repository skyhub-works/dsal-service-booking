# Proposal: list-card-badge

## 动机

Issue#3：首页服务列表卡片缺少报名状态与名额信息，用户无法在列表页判断活动是否还能报名，需逐一点进详情页查看。

## 目标

首页列表卡片增加：
1. 状态徽章：**報名中 / 即將滿額 / 已滿**（由 capacity 与 registered 派生，仅展示层规则）
2. 剩余名额文本：`剩餘 N 個名額`（N = capacity − registered，下限 0）

徽章派生规则（展示层，不改业务规则）：
- **已滿**：剩余 ≤ 0
- **即將滿額**：0 < 剩余 ≤ capacity × 10%
- **報名中**：其余情况

## 范围

- `models.py`：`query_activities` SELECT 末尾追加 `capacity,registered` 两栏（现有 r[0..7] 索引不变，index/detail 关联卡片向后兼容）
- `templates/index.html`：卡片渲染徽章与剩余名额（Jinja 派生，不新增后端路由/接口）
- `tests/test_list_cards.py`：新增展示断言（三态徽章＋剩余名额文本）

不改：业务规则、后台、详情页模板、数据库 schema、依赖（零新依赖）。

## 验收

1. 首页卡片显示状态徽章与剩余名额文本，三态规则正确
2. 全量 pytest 绿＋新增展示断言（含已满场景）
3. 既有页面零回归（详情页关联卡片、筛选/搜索不受影响）
4. commit 关联 Issue#3（Closes #3）
5. push/PR 后停下，merge 由用户人工执行