# Invalid runs index

This is the append-only anomaly A-event ledger. Every A row and linked failure record is immutable after its introducing commit.
Every `retry_id` is literal `none` forever. Resolution truth exists only in `anomalies/resolutions/index.md` and linked R records.
Counts are derived only from event rows. After Architecture v3 activation, only canonical event rows may be appended; snapshots and other prose are forbidden.

| anomaly_id | raw_id | reason | timestamp | retry_id | hash | link |
|---|---|---|---|---|---|---|
| A001 | P4-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:05:13+08:00 | none | 0be390cd6fafb7c54ea4e81a6188383b8be061182c93cd93b7295dd82a0eda8a | [record](A001.md) |
| A002 | P1-skill-R1 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:15:00+08:00 | none | 1aa6f128134648d71b9073e437d6a351aa76873e8f734f0d834ce508c3b1bf4e | [record](A002.md) |
| A003 | P6-baseline-R1 | initialization-contract-deviation | 2026-07-17T18:26:48+08:00 | none | b6de4588339041933036122e03e030ddbfe796e880099d67880c71782707a386 | [record](A003.md) |
| A004 | P3-skill-R2 | frozen-skill-bundle-byte-hash-mismatch+initialization-contract-deviation | 2026-07-17T18:35:34+08:00 | none | fe19dfcf4f7faf21077139c5aad582aa29ccbee86b77b396f7515483eadd128d | [record](A004.md) |
