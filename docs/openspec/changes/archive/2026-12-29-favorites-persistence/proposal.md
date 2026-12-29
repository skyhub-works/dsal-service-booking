# Proposal: favorites-persistence

## 问题（Issue#2 / BUG-01）

首页/详情页点击收藏（heart 变红／按钮变「已收藏」）后，刷新页面收藏状态消失。

## 根因

`static/js/app.js` 收藏状态仅存内存 `Set`（第 2 行 `const favs = new Set()`），无任何持久化；页面刷新后脚本重新加载，状态归零。`tests/test_app.py` 尾注明确收藏持久化无测试覆盖。

## 修复目标

收藏状态持久化到浏览器 `localStorage`：刷新后收藏保留、取消收藏亦持久、首页与详情页状态一致；补回归测试（pytest RED→GREEN）并以浏览器验证真实刷新行为。

## 方案取舍

选 localStorage 而非后端：后端方案需新增 API/session 接口，超出 hotfix「不涉及接口变更」边界；收藏是匿名演示功能，无跨设备需求，localStorage 零依赖、零后端改动。

## 范围

- 修改：`static/js/app.js`（持久化加载/保存，渲染逻辑不变）
- 新增：`tests/test_favorites.py`（持久化契约回归测试）
- 不动：模板、后端路由、数据库、CI；预计 2 个交付文件

## 验收

1. 刷新后收藏保留；取消收藏刷新后亦保留（浏览器验证）
2. 首页与详情页同一活动收藏状态一致（浏览器验证）
3. 回归测试先红后绿；全量 pytest 绿（前台＋后台无回归）
4. localStorage 不可用（隐私模式/解析失败）时降级为内存态，不抛错
5. commit 关联 Issue#2