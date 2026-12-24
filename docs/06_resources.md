# 06. 群友参考清单与首轮复现实验

初查于 2026-12-24。想看已有工具能做什么，先读下面三个项目的中文说明或示例。想核对关卡，直接看[两张地图的数据](#两张地图的数据)。想提供攻略，按[证据协议](04_witness_protocol.md)记录版本、配置和操作即可。

本轮核对了公开仓库、说明、部分配置和关卡 JSON，没有安装或运行第三方引擎。下表的功能来自各项目说明，尚未独立验证精度、速度或 JT8-3 支持程度。公开可读不等于允许复制和分发。引入代码前核对对应版本的许可，游戏数据、音视频和攻略另行确认权利范围。

## 最值得先看的三个模拟器

| 项目与查阅版本 | 已公开的做法 | 我们先验证什么 | 许可线索 |
|---|---|---|---|
| [ArkBattle](https://github.com/wfrfred/ArkBattle/tree/1ddcc97855bb25827beb84057c9fd2ef95724517) | TypeScript，30 Hz 步进，固定随机状态。可从同一帧分叉比较两种操作，有机制测试和独立棋盘 | 同一部署序列重放两次，比较阻挡、索敌与首次命中帧。当前重点是卫戍协议，需核对主线敌人和技能支持 | README 标注代码 GPL-3.0-or-later，明确排除原作内容 |
| [ArknightsCasterSimulator](https://github.com/coldmist-Luo15/ArknightsCasterSimulator/tree/987a40900226a8c69dcd4c8ae4ffa23ec592b9ee) | Python 术师队逐帧调轴，提供 0-4 示例、多种子回放、失败诊断和时间轴优化 | 先检查 `combat_unresolved`、`combat_scope`，再对照漏怪余血和技能受理帧。留意不同干员的版本差异，不能外推到全部职业 | 本轮未确认代码授权，先读说明和输出格式 |
| [ark_sim](https://github.com/wsylndg07/ark_sim/tree/70063f627f77dcb4ce246b728daecef67a5914db) | Rust、PyO3、快照恢复、批量回放及 MAA 导出，附 `main_1-7` 示例 | 先比对样例与原始 1-7 的地图、路线和敌人参数，再复测单核延迟。上游批量吞吐无法代表求解耗时 | [工作区配置](https://github.com/wsylndg07/ark_sim/blob/70063f627f77dcb4ce246b728daecef67a5914db/Cargo.toml) 声明 MIT，复用前核对具体包与数据条款 |

## 两张地图的数据

[Kengxxiao/ArknightsGameData 国服数据](https://github.com/Kengxxiao/ArknightsGameData/tree/947d8064edd40d0b0174d6cb87525d5153944d84/zh_CN/gamedata) 提供结构化表。先从 `excel/stage_table.json` 按 `code` 找到普通模式 `stageId` 和 `levelId`，再定位 `levels/` 下的小写路径。相同显示编号还可能有 `#f#` 等变体，不能只按显示编号取第一条。

下表从固定提交 `947d8064` 的两个文件直接读取，供导入器自检。该快照用于初查，尚未确认与课题 2026-12-02 基准完全一致。

| 普通关卡 | stageId 与原始文件 | 初始费用 `options.initialCost` | `waves` 长度 | `routes` 长度 | `enemyDbRefs` 长度 |
|---|---|---:|---:|---:|---:|
| 1-7 | [main_01-07](https://github.com/Kengxxiao/ArknightsGameData/blob/947d8064edd40d0b0174d6cb87525d5153944d84/zh_CN/gamedata/levels/obt/main/level_main_01-07.json) | 10 | 1 | 27 | 6 |
| JT8-3 | [main_08-17](https://github.com/Kengxxiao/ArknightsGameData/blob/947d8064edd40d0b0174d6cb87525d5153944d84/zh_CN/gamedata/levels/obt/main/level_main_08-17.json) | 15 | 4 | 51 | 4 |

数组长度仅用于检查是否读对文件。路线数不代表实际出怪数，波次间隔还要解释触发条件。按 `enemyDbRefs` 关联 `levels/enemydata/enemy_database.json`，保留关卡覆盖值。干员侧从 `excel/character_table.json`、`skill_table.json`、`uniequip_table.json` 起步。数值表不能单独确定同帧结算顺序和特殊技能行为。未确认数据再分发授权，优先保存来源、版本、校验值和转换脚本。

## 其他工具与资料

| 入口 | 用途与边界 |
|---|---|
| [OpenArknightsFBS](https://github.com/MooncellWiki/OpenArknightsFBS/tree/f05471ac6d2f2d5a9e249dc7b6cf8cde30880bb0) | 查 FlatBuffers 字段类型，覆盖关卡、敌人、干员、技能等表。用来解释字段和排查版本漂移，未确认复用授权 |
| [PRTS Wiki · JT8-3](https://prts.wiki/w/JT8-3) | 给熟悉游戏的群友核对路线、敌人和技能描述。记录页面修订时间，争议机制再查录像。本仓库已有 PRTS 干员名单脚本 |
| [MAA 战斗流程协议](https://github.com/MaaAssistantArknights/MaaAssistantArknights/blob/ace8360effe3dc7bc4535f5b4147fa59c2ec50ea/docs/zh-cn/protocol/copilot-schema.md) 与 [PRTS Plus](https://prts.plus/) | 对照编队、部署、开技和条件触发，搜集已有攻略线索。导入时展开可替换组并记录实际受理帧。MAA 主仓库代码为 AGPL-3.0，作业内容另核。执行已有作业不等于自主求解 |
| [Google OR-Tools · CP-SAT](https://developers.google.com/optimization/cp/cp_solver) · [源码与许可](https://github.com/google/or-tools) | Apache-2.0。适合判断是否还存在未覆盖十二人队、安排离散资源。求解器只能证明输入约束的结论，超时或 `UNKNOWN` 不能当作无解 |

## 下一轮怎么比较

1. **先核对输入。** 保存上游提交、关卡模式、数据摘要、队伍养成、操作和种子。先跑各自示例，随后挑两个引擎都支持的相同场景。若样例数据不一致，记录差异，暂缓横向测速。
2. **逐事件对照。** 用空场和一次部署两条短回放核对首个出怪、费用跳变、阻挡、首次伤害、首次漏怪或击杀。记录第一个分歧和时间误差。缺失机制必须可见，不能默认成功。
3. **分开测速。** 固定硬件、线程和版本，记录冷启动与预热后的单局中位数、P95、批量吞吐、快照恢复成本。另计从只给配队到得到结论的总时间和未知比例。
4. **决定复用范围。** 按机制覆盖、校准误差、可测试性、许可和维护成本选择直接接入、只做对照或自行实现。先产出一份有输入和日志的比较报告，再选择核心语言。

仍待查证的问题包括攻略组是否公开了从配队自动生成策略的可复现实验，以及 JT8-3 原议题是否已有完整证明。本清单不能据此判断社区进度。
