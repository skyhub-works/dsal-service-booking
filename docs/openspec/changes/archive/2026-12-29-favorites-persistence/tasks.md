# Tasks: favorites-persistence

## 1. 復現與失敗回歸

- [x] 1.1 復現缺陷並保存失敗證據：新增 tests/test_favorites.py 持久化契約測試，對當前代碼運行確認 RED（pytest 失敗輸出存證） <!-- comet-task:f06ba6c5-c8cd-4e2a-9e7e-7a409172ba04 -->

## 2. 持久化修復

- [x] 2.1 app.js 實現 localStorage 持久化（loadFavs/saveFavs，鍵 dsal_favs，異常降級），契約測試轉 GREEN；全量 pytest 綠；commit 關聯 Issue#2 <!-- comet-task:59cad8ea-ebb4-45e0-a00f-9a18fd3a6e8e -->

## 3. 行爲復驗與根因消除

- [x] 3.1 Browser 驗證刷新鏈路（首頁收藏→刷新仍在；詳情頁收藏→刷新仍在；取消→刷新仍取消；首頁/詳情頁交叉一致），截圖存證；確認根因（純內存 Set）已消除 <!-- comet-task:7522e7cd-572c-41e4-bbc7-9714ca6d83b9 -->