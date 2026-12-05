# Postmortem: `GET /api/devices` latency

**狀態：草稿** — 修復 PR 尚未合併，恢復指標待驗證。

## 摘要

2026-12-05，`GET /api/devices` 的 p95 延遲升至 1301 ms，超過 1000 ms 門檻；錯誤率為 0%。PR #2 合併後，今日告警數的查詢將 `created_at` 包進 `date()`，同時移除 `(device_id, created_at)` 複合索引，造成每台設備都觸發 `alarms` 全表掃描。修復方案已在本 PR 起草：改回可使用時間範圍索引的條件，並以線上建立方式恢復複合索引。修復後的服務 p95 與恢復時間待驗證。

## 時間線

| 時間（UTC） | 事件 |
|---|---|
| 2026-12-05 07:20 | PR #2 合併，變更今日 alarm 查詢並移除複合索引。 |
| 2026-12-05 07:25 | `GET /api/devices` 延遲升高；07:25 分桶 p95 為 1360.4 ms（19 次請求）。 |
| 2026-12-05（告警時間） | 收到告警：近 5 分鐘 30 次請求，p95 1301 ms；錯誤率 0%。 |
| 2026-12-05（排查） | `EXPLAIN ANALYZE` 確認對 `alarms` 執行 Seq Scan；每個設備子查詢移除約 2,549,930 筆資料，12 次循環，執行時間 1336.8 ms。 |
| 修復分支驗證 | 新查詢計畫使用 `ix_alarms_created` 的 Index Scan；`EXPLAIN ANALYZE` 執行時間 5.090 ms。這是查詢計畫驗證，不代表服務已部署或 p95 已恢復。 |
| 2026-12-05（修復分支驗證後） | PR 尚未合併；最新的 `ops metrics --since 5m` 分桶（07:25、07:30）p95 為 1267.4 ms 與 1403.0 ms，服務恢復尚未驗證。 |
| 待補 | 修復 PR 合併／部署與恢復後 p95 驗證。 |

## 影響

- 受影響功能：設備清單與依賴設備清單的儀表板資料。
- 使用者影響：設備清單載入延遲增加；沒有觀察到請求錯誤。
- 量測：告警近 5 分鐘 p95 1301 ms；`ops metrics --since 1h` 顯示 p95 1301.2 ms、錯誤率 0%。持續時間及受影響使用者數尚未確認。

## 根因

直接原因是 `date(alarms.created_at) = current_date` 對索引欄位套用函式，導致資料庫無法用 `created_at` 的範圍條件有效縮小掃描；而 `(device_id, created_at)` 複合索引也在同一變更中被移除。設備清單為每台設備執行相關子查詢，故全表掃描重複發生。

流程因素是索引移除的判斷只考慮 `created_at` 單欄索引，未驗證實際查詢計畫，也沒有針對大量歷史 alarm 資料的效能回歸檢查。

## 修正

- 本 PR：將條件改為限定當日的可索引時間範圍（`created_at >=` 當日開始、`created_at <` 次日開始），並新增 Alembic migration，以 `CREATE INDEX CONCURRENTLY` 恢復 `(device_id, created_at)` 索引，避免建索引期間阻塞寫入。
- PR 連結與合併狀態：[PR #3](https://github.com/hermes-course-demo/alarm-service/pull/3)，開啟中，尚未合併。
- 修復後 `ops metrics` p95 與 `EXPLAIN ANALYZE`：待部署後驗證。

## 預防

- 已在本 PR 加入 SQL 編譯回歸測試，確保 `created_at` 保持未包函式的範圍條件。
- 對移除或新增大型資料表索引的變更，要求附上代表性資料量下的 `EXPLAIN ANALYZE` 結果。
- 在 PR 檢查清單加入大型表查詢的索引使用／效能檢查，避免只依索引名稱推斷冗餘。
