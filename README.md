# JT8-3 任选 12 六星干员完美通关研究

本项目旨在系统性研究《明日方舟》社区经典难题：**是否存在一个任选 12 名六星干员的配队，无法在不扣除目标生命值的情况下通关主线关卡 JT8-3？**

## 目录结构

- `arknights_operator_parameter_en.csv` / `archive.zip`：原始工作区文件（经审计仅含 40 条 1–4 星干员记录，不含六星干员）。
- `data/raw/`：从 PRTS Wiki 抓取的原始 HTML 页面快照（`干员一览`、`干员上线时间一览`）。
- `data/operators_6star.csv` & `data/operators_6star.json`：按国服实装时间升序排列的全量 **142 名** 常规可编队六星干员数据集。
- `data/arknights_6star.db`：带多字段索引的 SQLite 数据库（支持按职业、分支、实装顺序、限定状态、部署位置等查询）。
- `data/priority_operators_pruned.csv`：按群友四条论点剪枝后得到的 **41 名** 优先检验干员名单。
- `data/pruning_summary.json`：各阶段剪枝组合数与理论验证耗时下界统计。
- `scripts/fetch_prts_operators.py`：从 PRTS Wiki 拉取全量干员与实装时间页面。
- `scripts/build_dataset.py`：解析原始 HTML 并构建 CSV、JSON 与 SQLite 数据库。
- `scripts/query_db.py`：SQLite 数据库命令行查询工具。
- `scripts/prune_and_estimate.py`：应用剪枝规则并计算配队数量与耗时下界。
- `docs/problem_analysis_and_subtheorems.md`：逼近路径、计算工具规划与 7 个待解决子定理。

## 快速查询示例

```powershell
# 查询前 60 名实装的狙击干员
python scripts/query_db.py --max-rank 60 --profession 狙击

# 执行自定义 SQL 查询各职业在前 60 名中的数量
python scripts/query_db.py --sql "SELECT profession, COUNT(*) AS cnt FROM operators_6star WHERE release_rank <= 60 GROUP BY profession ORDER BY cnt DESC"
```
