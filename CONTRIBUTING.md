# 协作与贡献指南（Contributing）

欢迎加入 **JT8-3 任选 12 六星完美通关** 长期研究课题！为了保证多人协作下数据、代码与证明结论的长期可追溯与可复现，请遵循以下规范。

---

## 1. 协作分工方向

你可以通过以下任意方式参与本课题：
1. **群聊线索与机制标定**：按[材料清单](docs/04_witness_protocol.md)分享录像时间点、已知配置及疑问即可。愿意整理的成员再按下方流程入库。
2. **少人通关证据（Witness）提交与复核**：整理或录制 1–12 人六星 JT8-3 完美通关录像，按 [04_witness_protocol.md](docs/04_witness_protocol.md) 提交 JSON 记录，或复核他人的提交。
3. **子定理推进与理论证明**：认领 [03_subtheorems.md](docs/03_subtheorems.md) 中 `[OPEN]` 状态的条目，提交形式化论证或数值验证脚本。
4. **计算工具开发**：先按[参考清单](docs/06_resources.md)复现已有引擎，参与关卡导入、离线回放、策略搜索及覆盖求解。
5. **数据集维护**：当游戏实装新六星干员或模组更新时，重跑 `scripts/` 验证数据兼容性并更新基准文档。

---

## 2. Git 提交与分支规范

### 分支命名
- 新功能 / 工具模块：`feat/<topic>`（如 `feat/cpsat-hypergraph-solver`）
- 新增 Witness 记录：`witness/<id-or-topic>`（如 `witness/w-0001-nightingale-surtr`）
- 子定理 / 文档更新：`docs/<topic>`（如 `docs/t4-dp-feasibility`）
- 问题修复：`fix/<topic>`

### Commit Message 规范（Conventional Commits v1.0.0）
所有提交信息**必须**遵循 `<type>[optional scope]: <description>` 格式：
- `feat`: 新功能、新求解器模块、新数据脚本
- `fix`: 修复代码或数据解析缺陷
- `docs`: 研究文档、子定理更新、规范调整
- `data`: 新增或修订 `data/witnesses/` 通关记录
- `refactor`: 重构代码结构
- `test`: 新增或完善自动化测试
- `chore`: 工程配置、依赖与忽略规则维护

示例：
- `data(witness): add 2-op clear W-0001 (Nightingale + Surtr)`
- `feat(solver): implement CP-SAT maximum independent set finder`
- `docs(subtheorems): update T4 status with JT8-3 wave 1 DP bound`

---

## 3. 产物与仓库整洁要求

- **严禁提交派生与原始大文件**：`data/raw/`（外部爬取快照）、`data/processed/`（生成的 CSV/JSON/SQLite 数据库）、视频录像、求解器日志均已纳入 `.gitignore`，不得强制 `git add -f`。
- **可复现优先**：任何数据处理或数学测算结果，必须提供可离线重跑的脚本（放在 `scripts/` 或 `src/jt8_3/`）。
- **提交前自检**：提交 PR 前请运行单元测试，确保 Witness Schema 与核心工具校验全部通过：
  ```powershell
  python -m unittest discover -s tests -v
  ```
