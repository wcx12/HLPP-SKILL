# Invalid runs index

本索引采用只追加（append-only）事件表。当前 invalid 数量始终从事件行计算，不维护可变首行计数。每个 invalid run 保留完整异常文件并追加一行；不得删除、覆盖或改写旧行。Invalid runs 不计入 24 个有效对话。

每个事件冻结字段为：`anomaly_id`、`raw_id`、`reason`、`timestamp`、`retry_id`、`hash`、`link`。`hash` 是异常文件 UTF-8 内容的 SHA-256；尚未产生可引用 retry artifact 时 `retry_id` 写 `none`，planned retry 写在 linked record 内。需要报告阶段快照时，在表后追加带时间戳的 snapshot，并注明从事件表计算的行数，不回写旧 snapshot。

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|
| A001 | P4-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:05:13+08:00 | none | 027df97975d226151525fd38848ee02e7ca029fc79b32decef7347a615bba484 | [record](A001.md) |
| A002 | P1-skill-R1 | initialization-contract-deviation | 2026-07-17T18:15:00+08:00 | none | c5178be175ecd903cb18ca6c12e1d9394bb0158246ad161661dc94b0d56adb98 | [record](A002.md) |
| A003 | P6-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:26:48+08:00 | none | 888b3c9424c3c941390003379a5df756cccb878fb94a319fc6c755ed2b0c9229 | [record](A003.md) |
| A004 | P3-skill-R2 | initialization-contract-deviation | 2026-07-17T18:35:34+08:00 | none | ca021cc854c9d969b00950c60b4edeb7b7025c00051f8569403b734b893923bf | [record](A004.md) |
