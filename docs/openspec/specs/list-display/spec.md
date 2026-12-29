# list-display Specification

## Purpose

TBD - created by archiving change list-card-badge. Update Purpose after archive.

## Requirements

### Requirement: 列表卡片状态徽章与剩余名额
首页服务列表卡片 SHALL 显示由 capacity 与 registered 派生的状态徽章（報名中／即將滿額／已滿）与剩余名额文本（剩余 = capacity − registered，下限 0）。派生规则：剩余 ≤ 0 为已滿；0 < 剩余 ≤ capacity × 10% 为即將滿額；其余为報名中。该规则 SHALL 仅作用于展示层，不改变业务状态与数据。

#### Scenario: 报名中卡片
- **WHEN** 活动剩余名额大于 capacity 的 10%（如 200 名额已报 156）
- **THEN** 卡片显示「報名中」徽章与「剩餘 44 個名額」文本

#### Scenario: 即将满额卡片
- **WHEN** 活动剩余名额大于 0 且不超过 capacity 的 10%（如 40 名额已报 38）
- **THEN** 卡片显示「即將滿額」徽章与「剩餘 2 個名額」文本

#### Scenario: 已满卡片
- **WHEN** 活动 registered ≥ capacity
- **THEN** 卡片显示「已滿」徽章，剩余名额文本显示 0，不出现负数

#### Scenario: 既有展示零回归
- **WHEN** 列表查询补充名额字段后渲染首页与详情页
- **THEN** 既有卡片信息（图片、类型、收藏按钮、链接）与详情页关联卡片渲染不变，筛选/搜索行为不变
