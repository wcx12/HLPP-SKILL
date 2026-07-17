# Invalid runs index

Invalid run count: 0

本索引采用只追加（append-only）记录。每个 invalid run 都必须保留完整异常文件，并在下方增加其相对链接、原实验 ID、invalid reason、时间和对应 `retry-N`；不得删除、覆盖或把新异常写回旧文件。Invalid runs 不计入 24 个有效对话。

| 序号 | 时间 | 原实验 ID | Invalid reason | 异常文件 | 后续 retry |
|---:|---|---|---|---|---|
