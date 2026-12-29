# Tasks: list-card-badge

## 1. 实施与验证

- [x] 1.1 新增 tests/test_list_cards.py 展示断言（三态徽章＋剩余名额文本＋详情页关联卡片零回归），对当前代码运行确认失败（当前首页无徽章）；models.query_activities SELECT 尾部追加 capacity,registered <!-- comet-task:80d2ba39-ea32-4cf6-8bf4-1cdc00124192 -->
- [x] 1.2 index.html 卡片渲染状态徽章与剩余名额（Jinja 派生，10% 阈值），展示断言转绿；全量 pytest 绿；commit 关联 Issue#3（Closes #3） <!-- comet-task:d406582c-3e07-4439-8b3d-21c28c4ce1ad -->
- [x] 1.3 Browser 复验首页列表徽章与剩余名额显示（含搜索/筛选后卡片），截图存证；确认既有卡片元素零回归 <!-- comet-task:980115d9-7ed7-40a3-b3d0-d7c1ccdac86b -->