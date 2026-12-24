# 明日方舟离线战斗仿真与配队判定研究

我们想让程序读入一关的数据和一支队伍，在比真人手操一局更短的时间内，找出完美通关打法或说明为什么无解。长期目标是跨关卡复用，逐步提高准确性、完备性和速度。**目前处于资料调研和数据准备阶段，尚无可运行的战斗求解器。**

首个综合案例沿用社区问题。在国服 2026-12-02 的 142 名常规六星中，是否存在一支十二人队，无论如何操作都无法在普通 JT8-3 零扣目标生命值通关？即使这个问题仍然开放，能离线复现和比较不同打法也有独立价值。

- **群友入门**　先看[参考项目和两关数据](docs/06_resources.md)，有少人录像或机制分歧可按[证据协议](docs/04_witness_protocol.md)提供线索。
- **开发起点**　先比较现有引擎，用 1-7 校准基础事件，再扩展到 JT8-3。详见[里程碑与验收](docs/02_research_roadmap.md)。
- **研究边界**　给定动作能回放、自动找到打法、严格证明无解分别验收。搜索超时保留为未知。实机用于初期校准和必要的分歧复核，日常批量判定以离线运行为目标。

## 文档导航

| 文档 | 内容摘要 |
| :--- | :--- |
| [01_problem_definition.md](docs/01_problem_definition.md) | 形式化符号定义、核心命题与基准公理（A1–A4：版本锚点、1潜/满潜、模组、RNG 口径） |
| [02_research_roadmap.md](docs/02_research_roadmap.md) | 通用模型、M0–M8 验收标准、组合搜索和反例证明 |
| [03_subtheorems.md](docs/03_subtheorems.md) | 7 项待解决子定理（T1–T7）注册表与证明/证伪路线 |
| [04_witness_protocol.md](docs/04_witness_protocol.md) | 少人通关证据（Witness）与候选反例的提交、格式与同行复核协议 |
| [05_dataset_and_pruning.md](docs/05_dataset_and_pruning.md) | 原始 CSV 审计、142 六星数据构建、经验剪枝与固定单局耗时估算 |
| [06_resources.md](docs/06_resources.md) | 数据入口、模拟器、攻略协议、许可与首轮复现实验 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 分支策略、Conventional Commits 规范与协作流程 |
| [CHANGELOG.md](CHANGELOG.md) | 研究里程碑与工程变更日志 |

---

## 项目目录结构

```text
jt8-3/
├── docs/                 # 课题规范、路线图、子定理注册表与基准报告
├── data/
│   ├── raw/              # [ignored] PRTS Wiki 原始网页快照（运行脚本获取）
│   ├── processed/        # [ignored] 自动生成的 CSV/JSON/SQLite 数据库与剪枝报告
│   └── witnesses/        # [tracked] 经审核的少人完美通关证据（JSON + Schema）
├── scripts/              # L1 数据拉取、建库、查询与剪枝测算脚本
├── src/jt8_3/            # 研究代码包骨架（仿真与求解待实现）
├── tests/                # 自动化格式与逻辑校验测试
├── pyproject.toml        # Python 工程与工具规范配置
├── CONTRIBUTING.md       # 协作指南
└── CHANGELOG.md          # 变更日志
```

---

## 快速开始（本地构建干员名单与剪枝统计）

脚本拉取实时页面，更新后可能与历史 142 人名单不同。复现实验需保留来源快照并核对版本。

> 环境要求：Python 3.11+（L1 数据构建与查询仅依赖 Python 标准库，零第三方依赖）。

```powershell
# 1. 拉取 PRTS Wiki 原始页面至 data/raw/
python scripts/fetch_prts_operators.py

# 2. 解析并构建按实装时间排序的 142 六星数据集与 SQLite 数据库至 data/processed/
python scripts/build_dataset.py

# 3. 执行群友四条论点剪枝与组合耗时估算
python scripts/prune_and_estimate.py

# 4. 使用 CLI 查询数据库（示例：前 60 名实装中的狙击干员）
python scripts/query_db.py --max-rank 60 --profession 狙击

# 5. 运行单元测试（校验 Witness Schema 等）
python -m unittest discover -s tests -v
```
