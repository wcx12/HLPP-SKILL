# Invalid runs index

本索引采用只追加（append-only）事件表。当前 invalid 数量始终从事件行计算，不维护可变首行计数。每个 invalid run 保留完整异常文件并追加一行；不得删除、覆盖或改写旧行。Invalid runs 不计入 24 个有效对话。

每个事件冻结字段为：`anomaly_id`、`raw_id`、`reason`、`timestamp`、`retry_id`、`hash`、`link`。`hash` 是异常文件 UTF-8 内容的 SHA-256；尚未重跑时 `retry_id` 写 `pending`。需要报告阶段快照时，在表后追加带时间戳的 snapshot，并注明从事件表计算的行数，不回写旧 snapshot。

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|

No anomaly events recorded.
