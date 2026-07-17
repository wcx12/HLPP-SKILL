# Invalid runs index

本索引采用只追加（append-only）事件表。当前 invalid 数量始终从事件行计算，不维护可变首行计数。每个 invalid run 保留完整异常文件并追加一行；不得删除、覆盖或改写旧行。Invalid runs 不计入 24 个有效对话。

每个事件冻结字段为：`anomaly_id`、`raw_id`、`reason`、`timestamp`、`retry_id`、`hash`、`link`。`hash` 是异常文件 UTF-8 内容的 SHA-256；尚未产生可引用 retry artifact 时 `retry_id` 写 `none`，planned retry 写在 linked record 内。需要报告阶段快照时，在表后追加带时间戳的 snapshot，并注明从事件表计算的行数，不回写旧 snapshot。

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|
| A001 | P4-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:05:13+08:00 | none | 0be390cd6fafb7c54ea4e81a6188383b8be061182c93cd93b7295dd82a0eda8a | [record](A001.md) |
| A002 | P1-skill-R1 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:15:00+08:00 | none | 1aa6f128134648d71b9073e437d6a351aa76873e8f734f0d834ce508c3b1bf4e | [record](A002.md) |
| A003 | P6-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:26:48+08:00 | none | b6de4588339041933036122e03e030ddbfe796e880099d67880c71782707a386 | [record](A003.md) |
| A004 | P3-skill-R2 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:35:34+08:00 | none | fe19dfcf4f7faf21077139c5aad582aa29ccbee86b77b396f7515483eadd128d | [record](A004.md) |
