# Design: favorites-persistence（hotfix 簡版）

## 方案

`static/js/app.js` 最小改造，渲染與事件結構不變：

1. 存儲鍵 `dsal_favs`，值為活動 id 字符串數組的 JSON。
2. 初始化：`loadFavs()` 讀 `localStorage.getItem("dsal_favs")` → `JSON.parse` → 過濾字符串項 → `new Set(...)`；任何異常（無 localStorage、JSON 損壞）返回空 Set。
3. 點擊切換後：`saveFavs()` 以 `try/catch` 包 `localStorage.setItem("dsal_favs", JSON.stringify([...favs]))`；寫失敗（隱私模式/配額）靜默降級為內存態，本次會話內收藏仍可用。
4. `render()` 與按鈕綁定邏輯保持原樣（heart 類名切換／詳情頁文案切換）。

## 取捨

- localStorage 而非後端：見 proposal；匿名演示、零接口變更。
- 存 id 數組而非對象映射：與現有 `Set.has(btn.dataset.id)`（字符串）直接對齊，無需類型轉換。
- 損壞數據直接重置為空而非嘗試修復：演示場景代價最低，避免半損壞狀態擴散。

## 回歸測試策略

項目測試棧為純 pytest（CI 僅 Python，零新依賴約束），無 JS runner：

- `tests/test_favorites.py`：經 Flask test client 取 `/static/js/app.js`，斷言持久化契約——存在 `localStorage.getItem`/`setItem` 與存儲鍵 `dsal_favs`，且初始化路徑調用加載（防止回退為純內存 Set）。當前代碼必紅，修復後轉綠。
- 真實刷新行為由 Browser 子代理驗證：首頁收藏→刷新仍在；詳情頁收藏→刷新仍在；取消→刷新仍取消；首頁/詳情頁交叉一致。截圖存證。
- 全量 pytest 確認前台＋後台零回歸。

## 風險

- 靜態契約測試不執行 JS，行為正確性依賴瀏覽器驗證補足（已列為任務）。
- localStorage 按域名隔離，換端口/域名後收藏不跟隨——演示場景可接受，不做遷移。