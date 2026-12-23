# JT8-3 通关证据目录（Witnesses）

本目录用于长期沉淀经过同行复核的 JT8-3 六星完美通关记录（1–12 人），作为 L2 超图覆盖求解器的输入数据源。

## 文件命名与规范

- 每个通关证据保存为独立 JSON 文件：`w_0001.json`、`w_0002.json` …
- 详细字段定义与复核流程请参阅 [04_witness_protocol.md](file:///d:/neuTra1/jt8-3/docs/04_witness_protocol.md) 与 [schema.json](file:///d:/neuTra1/jt8-3/data/witnesses/schema.json)。
- 提交前务必运行 `python -m unittest discover -s tests -v` 校验所有记录格式与干员名称合法性。
