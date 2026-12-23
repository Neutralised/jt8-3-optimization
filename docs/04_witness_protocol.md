# 04. 少人通关证据（Witness）与反例提交协议

本课题的核心严谨性建立在**可复现、可审计的实机通关证据（Witness）**之上。任何向 `data/witnesses/` 提交的新通关记录，均须符合本协议规范。

---

## 4.1 什么是有效的 Witness？

一条有效的 Witness $C \subseteq U$ 必须同时满足：
1. **干员合法**：$C$ 中所有干员均属于基准干员池 $U$（常规六星干员），且 $1 \le |C| \le 12$，无助战干员，无非六星干员凑数。
2. **结果完美**：关卡为 JT8-3 普通模式，结算时 **目标生命值未扣除（0 漏怪）**。
3. **证据可复现**：提供公开可访问的完整一镜到底录像链接（如 Bilibili BV 号、YouTube 链接等），视频中需清晰展示编队界面（技能、模组、潜能）与完整战斗结算画面。
4. **公理标注完整**：明确标注所需最低潜能（`P1` / `P6`）、模组要求、以及随机性依赖程度（`deterministic` / `low` / `high`）。

---

## 4.2 存证格式规范

所有 Witness 以 JSON 文件存放在 `data/witnesses/` 下（例如 `data/witnesses/w_0001.json`），结构须通过 [schema.json](file:///d:/neuTra1/jt8-3/data/witnesses/schema.json) 校验。示例：

```json
{
  "id": "W-0001",
  "operators": ["夜莺", "史尔特尔"],
  "stage": "JT8-3",
  "perfect_clear": true,
  "potential_requirement": "P1",
  "module_requirement": "史尔特尔 X模组3级",
  "rng_level": "deterministic",
  "clear_time_seconds": 215,
  "video_url": "https://www.bilibili.com/video/BVxxxxxxxxxx",
  "submitted_by": "author_handle",
  "verified_by": ["reviewer_handle"],
  "verified_at": "2026-12-23",
  "notes": "示例占位，实际提交须附真实可复现录像"
}
```

---

## 4.3 审核与复现流程（Peer Review）

1. **提交**：贡献者创建 PR，新增 Witness JSON 文件并运行 `tests/test_witness_schema.py` 确保格式与干员名合法。
2. **独立复核**：至少 1 名非提交者成员核查视频内容：
   - 核对编队人数与干员名单是否与 JSON 一致；
   - 核对关卡是否为 JT8-3（非 H8-4 或其他关卡）、是否 0 漏怪；
   - 核对是否存在未标注的潜能/模组/极低概率凹 RNG 依赖。
3. **入库与重算**：合并至主分支后，触发 L2 超图求解器重算当前 $\alpha(\mathcal{H})$ 与最新候选反例配队 $S^*$，并在 `CHANGELOG.md` 中记录覆盖里程碑。

---

## 4.4 候选反例（Candidate Counterexample）登记流程

若求解器或人工构筑出一个被认为极难通关的 12 人配队 $S^*$：
- 在 Issue 中使用 `[Counterexample]` 标签发起悬赏攻关，列出 12 名干员、公理口径及初步瓶颈分析；
- 若在攻关中被某子集 $C \subseteq S^*$ 击破，则将 $C$ 按 4.2 节规范转为正式 Witness 提交；
- 若经过充分攻关仍无解，则转入子定理 T4–T6 进行松弛上界建模，尝试构造严格不可行性证明。
