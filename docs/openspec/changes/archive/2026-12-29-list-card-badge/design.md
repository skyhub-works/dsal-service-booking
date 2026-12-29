# Design: list-card-badge（tweak 简版）

## 方案

1. **数据层（最小改动）**：`models.query_activities` 的 SELECT 由 8 栏扩为 10 栏，`capacity,registered` 追加在 `image` 之后（r[8]、r[9]）。现有消费方按索引取值：index.html 用 r[0..7]，detail.html 关联卡片用 r[0]/r[2]/r[7]，尾部追加不破坏任何既有索引。
2. **展示层**：index.html 卡片内用 Jinja 派生：
   - `{% set remaining = [r[8] - r[9], 0] | max %}`
   - 徽章：`remaining <= 0` → 已滿（红）；`remaining <= r[8] * 0.1` → 即將滿額（琥珀）；否则 報名中（绿）
   - 文本：`剩餘 {{ remaining }} 個名額`
   - 徽章放在卡片图片左上类型标签旁或正文行，沿用 Tailwind 既有样式词汇（bg-emerald-100/text-emerald-700 等），不引入新依赖。
3. **测试**：`tests/test_list_cards.py` 复用 conftest 的隔离 DB fixture；种子数据覆盖報名中（讲座 44/200）与即將滿額（机器人 2/40）；用 SQL 将某活动 registered 置满覆盖已滿。断言首页 HTML 含三态徽章文案与剩余名额文本；另断言详情页关联卡片仍正常渲染（零回归）。

## 取舍

- 阈值 10% 为展示层派生规则，写入 delta spec；不新增状态字段、不改 status 白名单（业务规则不变）。
- 不改 app.py：Jinja 内联派生足够，避免扩大改动面。
- capacity 为 0 或负值等异常数据按剩余 ≤ 0 归入已滿，不抛错。

## 风险

- query 栏序变化影响既有消费方 → 尾部追加＋全量 pytest＋详情页断言覆盖。
- 种子数据无已满样本 → 测试内构造，Browser 复验用临时数据或仅验证两态＋测试覆盖第三态。