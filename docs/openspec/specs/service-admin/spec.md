# service-admin Specification

## Purpose

提供後台服務管理能力：管理員對服務/培訓/活動進行創建、編輯、刪除、發布與狀態管理，並按角色與所屬機構限定可管理範圍。

## Requirements

### Requirement: 後台服務列表頁
系統 SHALL 向已登入管理員提供服務列表管理頁，每行顯示五欄：服務名稱、服務機構、服務時間、當前狀態、創建時間。

#### Scenario: super 查看全部服務
- **WHEN** 超級管理員打開服務列表頁
- **THEN** 列表包含所有機構的服務（含各狀態），每行顯示五欄信息

#### Scenario: normal 僅查看本機構服務
- **WHEN** 普通管理員打開服務列表頁
- **THEN** 列表只包含其所屬機構的服務，不出現其他機構的服務

### Requirement: 創建服務
系統 SHALL 允許管理員創建新服務；新服務初始狀態為草稿（draft），並記錄創建時間。普通管理員創建的服務 MUST 歸屬於其負責機構。

#### Scenario: 創建草稿服務
- **WHEN** 管理員提交合法的服務表單（名稱、機構、時間等必填項齊全）
- **THEN** 系統創建新服務，狀態為 draft，記錄創建時間，且前台不可見

#### Scenario: 必填項缺失
- **WHEN** 管理員提交的表單缺少服務名稱等必填項
- **THEN** 系統拒絕創建並提示缺失項

#### Scenario: normal 不能為他機構創建
- **WHEN** 普通管理員嘗試為非本人負責的機構創建服務
- **THEN** 系統拒絕操作並返回 403

### Requirement: 編輯服務
系統 SHALL 允許管理員編輯其管理範圍內服務的內容欄位。

#### Scenario: 編輯本機構服務
- **WHEN** 普通管理員編輯本機構服務的名稱/時間/描述等欄位並提交
- **THEN** 系統保存修改，列表頁顯示更新後內容

#### Scenario: normal 越權編輯返回 403
- **WHEN** 普通管理員嘗試編輯其他機構的服務
- **THEN** 系統拒絕操作並返回 403，數據不被修改

### Requirement: 刪除服務
系統 SHALL 允許管理員刪除其管理範圍內的服務，刪除前需用戶確認。

#### Scenario: 刪除服務
- **WHEN** 管理員對範圍內服務確認刪除
- **THEN** 該服務從數據庫移除，列表頁與前台均不再出現

#### Scenario: normal 越權刪除返回 403
- **WHEN** 普通管理員嘗試刪除其他機構的服務
- **THEN** 系統拒絕操作並返回 403，數據不被刪除

### Requirement: 發布與取消發布
系統 SHALL 支持將草稿服務發布（draft→published）與取消發布（published→draft）；前台只顯示 published 服務。

#### Scenario: 發布後前台可見
- **WHEN** 管理員將草稿服務發布
- **THEN** 狀態變為 published，前台列表與詳情頁可訪問該服務

#### Scenario: 取消發布後前台隱藏
- **WHEN** 管理員將已發布服務取消發布
- **THEN** 狀態回到 draft，前台列表不再顯示，前台詳情頁返回 404

### Requirement: 設置狀態
系統 SHALL 允許管理員在 draft/published/ended/cancelled 四種狀態間設置服務狀態；非 published 狀態的服務前台均不可見。

#### Scenario: 設置為已結束
- **WHEN** 管理員將已發布服務狀態設置為 ended
- **THEN** 列表頁顯示「已結束」，前台不再顯示該服務

#### Scenario: 非法狀態值被拒絕
- **WHEN** 提交的狀態值不在四種合法狀態之內
- **THEN** 系統拒絕修改並提示非法狀態

### Requirement: 機構範圍權限
系統 SHALL 按角色限定管理範圍：super 可管理所有機構的服務；normal 僅可管理本人負責機構的服務，任何越權操作 MUST 返回 403。

#### Scenario: super 跨機構操作
- **WHEN** 超級管理員編輯/刪除/發布任意機構的服務
- **THEN** 操作正常執行

#### Scenario: normal 越權查看詳情返回 403
- **WHEN** 普通管理員嘗試打開其他機構服務的編輯頁
- **THEN** 系統返回 403
