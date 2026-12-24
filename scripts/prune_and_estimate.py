"""Apply community heuristic pruning rules to the 6-star operator dataset and compute search space bounds."""

from __future__ import annotations

import csv
import json
import math
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "processed" / "arknights_6star.db"
OUT_DIR = ROOT / "data" / "processed"

SQUAD_SIZE = 12
FASTEST_CLEAR_SECONDS = 160  # Fixed duration assumption for a manual run, not a solver bound.
SECONDS_PER_YEAR = 365.2425 * 24 * 3600


def format_duration(total_seconds: float) -> dict[str, float | str]:
    years = total_seconds / SECONDS_PER_YEAR
    days = total_seconds / 86400
    hours = total_seconds / 3600
    if years >= 1e8:
        human = f"{years / 1e8:.4f} 亿年"
    elif years >= 1e4:
        human = f"{years / 1e4:.4f} 万年"
    elif years >= 1:
        human = f"{years:,.2f} 年"
    elif days >= 1:
        human = f"{days:,.2f} 天"
    else:
        human = f"{hours:,.2f} 小时"
    return {
        "total_seconds": total_seconds,
        "years": years,
        "human_readable": human,
    }


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    all_ops = [dict(r) for r in conn.execute("SELECT * FROM operators_6star ORDER BY release_rank ASC").fetchall()]
    conn.close()

    total_n = len(all_ops)
    first_60 = [op for op in all_ops if op["release_rank"] <= 60]

    # Stepwise pruning on first 60
    no_eunectes = [op for op in first_60 if op["name_zh"] != "森蚺"]
    no_medic_vanguard = [op for op in no_eunectes if op["profession"] not in ("医疗", "先锋")]
    priority_pool = [
        op
        for op in no_medic_vanguard
        if op["profession"] != "狙击" or op["name_zh"] == "早露"
    ]

    # Check if Rosa (早露) is in priority_pool
    rosa_in_pool = any(op["name_zh"] == "早露" for op in priority_pool)
    assert rosa_in_pool, "早露 must be in priority_pool"

    # Also compute an optional stricter variant: exclude healing defenders/supporters (塞雷娅, 瑕光, 浊心斯卡蒂)
    # just as a reference sensitivity analysis (not overriding the primary community rules)
    healer_like = {"塞雷娅", "瑕光", "浊心斯卡蒂"}
    priority_no_offhealers = [op for op in priority_pool if op["name_zh"] not in healer_like]

    stages = [
        ("Stage 0: 全量六星干员 (Baseline)", total_n, math.comb(total_n, SQUAD_SIZE)),
        ("Stage 1: 实装时间前 60 名 (论点4)", len(first_60), math.comb(len(first_60), SQUAD_SIZE)),
        ("Stage 2: 剔除「森蚺」 (论点4+1)", len(no_eunectes), math.comb(len(no_eunectes), SQUAD_SIZE)),
        (
            "Stage 3: 剔除全部「医疗」与「先锋」 (论点4+1+2)",
            len(no_medic_vanguard),
            math.comb(len(no_medic_vanguard), SQUAD_SIZE),
        ),
        (
            "Stage 4A: 狙击位仅保留「早露」 (可选早露, 论点4+1+2+3)",
            len(priority_pool),
            math.comb(len(priority_pool), SQUAD_SIZE),
        ),
        (
            "Stage 4B: 狙击位仅保留且必带「早露」 (早露固定占1位)",
            len(priority_pool),
            math.comb(len(priority_pool) - 1, SQUAD_SIZE - 1),
        ),
        (
            "Stage 5 (扩展参考): 在 4B 基础上再剔除3名强治疗非医疗干员(塞雷娅/瑕光/浊心斯卡蒂)",
            len(priority_no_offhealers),
            math.comb(len(priority_no_offhealers) - 1, SQUAD_SIZE - 1),
        ),
    ]

    summary_rows = []
    print("=== 剪枝阶段与组合数/验证耗时估算 (按单局 160s = 2:40 计算) ===")
    for label, pool_n, combos in stages:
        dur = format_duration(combos * FASTEST_CLEAR_SECONDS)
        # Also compute time if 10,000 parallel verifiers run 24/7
        dur_10k = format_duration(combos * FASTEST_CLEAR_SECONDS / 10000)
        summary_rows.append(
            {
                "stage": label,
                "pool_size": pool_n,
                "squad_combinations": combos,
                "single_thread_seconds": combos * FASTEST_CLEAR_SECONDS,
                "single_thread_years": dur["years"],
                "single_thread_human": dur["human_readable"],
                "parallel_10k_human": dur_10k["human_readable"],
            }
        )
        print(
            f"- {label}\n"
            f"  干员池: {pool_n} 人 | 配队数: {combos:,} | "
            f"单机串行估算: {dur['human_readable']} | 万机并行估算: {dur_10k['human_readable']}"
        )

    print("\n=== 前 60 名六星职业分布 ===")
    print(dict(Counter(op["profession"] for op in first_60)))

    print("\n=== 被剔除的前 60 名干员明细 ===")
    removed_eunectes = [op["name_zh"] for op in first_60 if op["name_zh"] == "森蚺"]
    removed_medic = [op["name_zh"] for op in first_60 if op["profession"] == "医疗"]
    removed_vanguard = [op["name_zh"] for op in first_60 if op["profession"] == "先锋"]
    removed_sniper = [
        op["name_zh"] for op in first_60 if op["profession"] == "狙击" and op["name_zh"] != "早露"
    ]
    print(f"剔除森蚺 ({len(removed_eunectes)}): {', '.join(removed_eunectes)}")
    print(f"剔除医疗 ({len(removed_medic)}): {', '.join(removed_medic)}")
    print(f"剔除先锋 ({len(removed_vanguard)}): {', '.join(removed_vanguard)}")
    print(f"剔除其他狙击 ({len(removed_sniper)}): {', '.join(removed_sniper)}")

    print(f"\n=== 优先检验干员名单 (共 {len(priority_pool)} 人) ===")
    print("职业分布:", dict(Counter(op["profession"] for op in priority_pool)))
    for op in priority_pool:
        print(
            f"  #{op['release_rank']:2d} | {op['release_date_cn']} | {op['name_zh']:8s} | "
            f"{op['profession']}/{op['subprofession']} | 费用:{op['cost']} 阻挡:{op['block']}"
        )

    # Save priority operator list CSV & pruning summary JSON
    csv_cols = [
        "release_rank",
        "name_zh",
        "name_en",
        "profession",
        "subprofession",
        "position",
        "release_date_cn",
        "cost",
        "block",
        "hp",
        "atk",
        "def",
        "res",
        "is_limited",
    ]
    priority_csv = OUT_DIR / "priority_operators_pruned.csv"
    with priority_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_cols)
        writer.writeheader()
        for op in priority_pool:
            writer.writerow({c: op[c] for c in csv_cols})

    summary_json = OUT_DIR / "pruning_summary.json"
    summary_json.write_text(
        json.dumps(
            {
                "squad_size": SQUAD_SIZE,
                "fastest_clear_seconds": FASTEST_CLEAR_SECONDS,
                "removed": {
                    "eunectes": removed_eunectes,
                    "medic": removed_medic,
                    "vanguard": removed_vanguard,
                    "other_snipers": removed_sniper,
                },
                "priority_pool_count": len(priority_pool),
                "priority_pool_profession_counts": dict(Counter(op["profession"] for op in priority_pool)),
                "stages": summary_rows,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"\nSaved {priority_csv} and {summary_json}")


if __name__ == "__main__":
    main()
