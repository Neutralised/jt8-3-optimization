# JT8-3 任选 12 名六星干员完美通关研究课题

> **核心问题**：在《明日方舟》当前版本（$|U| = 142$ 名常规六星干员）中，是否存在一个任选 12 名六星干员的配队，无法在不扣除目标生命值的情况下通关主线关卡 **JT8-3（昂首，足践烈焰）**？

本项目旨在将社区长期争论的该议题转化为一个**公理清晰、证据可复现、工具链可迭代的长期协作研究课题**，通过**超图独立集覆盖（Witness-Guided CEGAR）**与**关卡瓶颈松弛上界**实现双向逼近。

---

## 文档导航

| 文档 | 内容摘要 |
| :--- | :--- |
| [01_problem_definition.md](file:///d:/neuTra1/jt8-3/docs/01_problem_definition.md) | 形式化符号定义、核心命题与基准公理（A1–A4：版本锚点、1潜/满潜、模组、RNG 口径） |
| [02_research_roadmap.md](file:///d:/neuTra1/jt8-3/docs/02_research_roadmap.md) | 双向收敛框架、L1–L4 四层计算工具架构与分阶段里程碑 |
| [03_subtheorems.md](file:///d:/neuTra1/jt8-3/docs/03_subtheorems.md) | 7 项待解决子定理（T1–T7）注册表与证明/证伪路线 |
| [04_witness_protocol.md](file:///d:/neuTra1/jt8-3/docs/04_witness_protocol.md) | 少人通关证据（Witness）与候选反例的提交、格式与同行复核协议 |
| [05_dataset_and_pruning.md](file:///d:/neuTra1/jt8-3/docs/05_dataset_and_pruning.md) | 原始 CSV 审计、142 六星数据构建与群友四条论点剪枝/耗时下界基准 |
| [CONTRIBUTING.md](file:///d:/neuTra1/jt8-3/CONTRIBUTING.md) | 分支策略、Conventional Commits 规范与协作流程 |
| [CHANGELOG.md](file:///d:/neuTra1/jt8-3/CHANGELOG.md) | 研究里程碑与工程变更日志 |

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
├── src/jt8_3/            # 核心研究代码包（L2 求解器 / L3 松弛模型 / L4 仿真器）
├── tests/                # 自动化格式与逻辑校验测试
├── pyproject.toml        # Python 工程与工具规范配置
├── CONTRIBUTING.md       # 协作指南
└── CHANGELOG.md          # 变更日志
```

---

## 快速开始（本地复现 L1 数据与剪枝基准）

> 环境要求：Python 3.11+（L1 数据构建与查询仅依赖 Python 标准库，零第三方依赖）。

```powershell
# 1. 拉取 PRTS Wiki 原始页面至 data/raw/
python scripts/fetch_prts_operators.py

# 2. 解析并构建按实装时间排序的 142 六星数据集与 SQLite 数据库至 data/processed/
python scripts/build_dataset.py

# 3. 执行群友四条论点剪枝与组合耗时下界测算
python scripts/prune_and_estimate.py

# 4. 使用 CLI 查询数据库（示例：前 60 名实装中的狙击干员）
python scripts/query_db.py --max-rank 60 --profession 狙击

# 5. 运行单元测试（校验 Witness Schema 等）
python -m unittest discover -s tests -v
```
