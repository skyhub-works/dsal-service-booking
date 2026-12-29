# favorites Specification

## Purpose

TBD - created by archiving change favorites-persistence. Update Purpose after archive.

## Requirements

### Requirement: 收藏狀態持久化
系統 SHALL 將用戶的收藏狀態持久化到瀏覽器 localStorage（鍵 `dsal_favs`），頁面刷新或重新打開後收藏狀態 SHALL 保留；取消收藏 SHALL 同樣持久。

#### Scenario: 收藏後刷新保留
- **WHEN** 用戶在首頁或詳情頁點擊收藏某活動後刷新頁面
- **THEN** 該活動仍顯示已收藏狀態（heart 變紅／按鈕文案「已收藏」）

#### Scenario: 取消收藏後刷新保留
- **WHEN** 用戶取消某活動的收藏後刷新頁面
- **THEN** 該活動顯示未收藏狀態

#### Scenario: 首頁與詳情頁狀態一致
- **WHEN** 用戶在首頁收藏某活動後導航到該活動詳情頁（或反向操作）
- **THEN** 同一活動在兩頁顯示相同的收藏狀態

#### Scenario: 存儲不可用時降級
- **WHEN** localStorage 不可用（隱私模式、配額耗盡）或已存數據損壞
- **THEN** 頁面腳本不拋錯，收藏在本次會話內仍可用（內存態），損壞數據重置為空
