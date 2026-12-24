# Changelog

本项目采用 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范记录课题研究里程碑与工程演进。

## [Unreleased]

### 2026-12-24 研究方向调整
- 将跨关卡离线回放、自动攻略与配队判定分阶段验收，保留 JT8-3 作为综合案例。
- 新增[资料清单](docs/06_resources.md)，记录两关数据、模拟器、许可线索及复现实验。
- 区分实机证据、离线结论与未知结果，补充组合搜索和单调性审计条件。修正固定 160 秒估算的含义。

### Added
- 建立长期协作研究文档体系：`docs/01_problem_definition.md` 至 `docs/05_dataset_and_pruning.md`。
- 新增协作规范 [CONTRIBUTING.md](CONTRIBUTING.md)、项目配置 [pyproject.toml](pyproject.toml) 与 `src/jt8_3/` 核心包骨架。
- 新增 `data/witnesses/schema.json` 少人通关证据规范与自动化单元测试 `tests/test_witness_schema.py`。

### Changed
- 升级 `.gitignore`，全面排除 `data/raw/`、`data/processed/`、数据库、求解器输出、媒体录像及各类开发缓存产物。
- 调整 `scripts/build_dataset.py`、`scripts/query_db.py`、`scripts/prune_and_estimate.py` 将衍生文件统一输出/读取至 `data/processed/`。

## [0.1.0] - 2026-12-23

### Added
- 初始化仓库并完成原始 `arknights_operator_parameter_en.csv` 数据审计（确认仅含 40 条 1–4 星干员记录）。
- 实现 L1 数据管道：从 PRTS Wiki 抓取并构建按国服实装时间排序的 142 名六星干员数据集与 SQLite 索引数据库。
- 完成群友四条经验论点的逐级剪枝（41 人优先池）及基于 speedrun.com `2:40` 基准的理论验证耗时下界测算。
- 提出基于单调性的超图独立集覆盖框架（Witness-Guided CEGAR）及 7 项待解决子定理（T1–T7）。
