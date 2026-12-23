"""Parse PRTS Wiki raw HTML files into a clean 6-star Arknights operator dataset and SQLite DB."""

from __future__ import annotations

import csv
import html
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DATA_DIR = ROOT / "data" / "processed"


def parse_e2_int(raw: str | None) -> int | None:
    """Parse PRTS numeric values like '18→20' or '2→3' or '20', returning the E2 (final) integer."""
    if not raw:
        return None
    nums = re.findall(r"-?\d+", raw)
    return int(nums[-1]) if nums else None


def parse_operator_list(html_text: str) -> dict[str, dict[str, Any]]:
    """Parse #filter-data divs from PRTS 干员一览."""
    pattern = re.compile(r'<div\s+([^>]*data-zh="[^"]+"[^>]*)>')
    attr_pattern = re.compile(r'data-([a-z0-9-]+)="([^"]*)"')
    operators: dict[str, dict[str, Any]] = {}

    for match in pattern.finditer(html_text):
        attr_str = match.group(1)
        attrs = {k: html.unescape(v).strip() for k, v in attr_pattern.findall(attr_str)}
        zh_name = attrs.get("zh")
        if not zh_name:
            continue
        rarity_zero_based = int(attrs["rarity"]) if attrs.get("rarity", "").isdigit() else -1
        operators[zh_name] = {
            "name_zh": zh_name,
            "name_en": attrs.get("en", ""),
            "name_ja": attrs.get("ja", ""),
            "char_id": attrs.get("char-id", ""),
            "code_id": attrs.get("id", ""),
            "rarity": rarity_zero_based + 1,  # PRTS data-rarity is 0-indexed (5 => 6-star)
            "profession": attrs.get("profession", ""),
            "subprofession": attrs.get("subprofession", ""),
            "position": attrs.get("position", ""),
            "sex": attrs.get("sex", ""),
            "nation": attrs.get("nation", ""),
            "faction": attrs.get("ingame-faction", ""),
            "hp": parse_e2_int(attrs.get("hp")),
            "atk": parse_e2_int(attrs.get("atk")),
            "def": parse_e2_int(attrs.get("def")),
            "res": parse_e2_int(attrs.get("res")),
            "redeploy_time": attrs.get("re-deploy", ""),
            "cost": parse_e2_int(attrs.get("cost")),
            "cost_raw": attrs.get("cost", ""),
            "block": parse_e2_int(attrs.get("block")),
            "block_raw": attrs.get("block", ""),
            "attack_interval": attrs.get("interval", ""),
            "tags": attrs.get("tag", ""),
            "obtain_method": attrs.get("obtain-method", ""),
            "sort_id": int(attrs["sortid"]) if attrs.get("sortid", "").isdigit() else 999999,
        }
    return operators


def parse_cn_datetime(raw: str) -> str:
    """Convert '2019年4月30日 10:00' to ISO '2019-04-30 10:00'."""
    m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日(?:\s*(\d{1,2}):(\d{2}))?", raw)
    if not m:
        return raw.strip()
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh = int(m.group(4)) if m.group(4) else 0
    mm = int(m.group(5)) if m.group(5) else 0
    return f"{y:04d}-{mo:02d}-{d:02d} {hh:02d}:{mm:02d}"


def parse_release_dates(html_text: str) -> list[dict[str, Any]]:
    """Parse table rows from PRTS 干员上线时间一览."""
    table_m = re.search(r"<table[^>]*>(.*?)</table>", html_text, flags=re.S)
    if not table_m:
        raise ValueError("Could not find release dates table in HTML.")
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", table_m.group(1), flags=re.S)
    records: list[dict[str, Any]] = []

    for row_idx, row_html in enumerate(rows[1:], start=1):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, flags=re.S)
        if len(cells) < 5:
            continue
        clean = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in cells
        ]
        name_zh = clean[0]
        rarity_m = re.search(r"\d+", clean[1])
        rarity = int(rarity_m.group(0)) if rarity_m else 0
        release_raw = clean[2]
        release_iso = parse_cn_datetime(release_raw)
        release_date = release_iso[:10] if len(release_iso) >= 10 else ""
        release_event = clean[3]
        main_obtain = clean[4]
        records.append(
            {
                "table_order": row_idx,
                "name_zh": name_zh,
                "rarity": rarity,
                "release_time_cn_raw": release_raw,
                "release_time_cn": release_iso,
                "release_date_cn": release_date,
                "release_event": release_event,
                "main_obtain": main_obtain,
            }
        )
    return records


def build_sqlite(records: list[dict[str, Any]], db_path: Path) -> None:
    """Write 6-star operator records into an indexed SQLite database."""
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE operators_6star (
            release_rank INTEGER PRIMARY KEY,
            name_zh TEXT NOT NULL UNIQUE,
            name_en TEXT,
            char_id TEXT,
            profession TEXT NOT NULL,
            subprofession TEXT,
            position TEXT,
            release_time_cn TEXT NOT NULL,
            release_date_cn TEXT NOT NULL,
            release_event TEXT,
            is_limited INTEGER NOT NULL,
            obtain_method TEXT,
            hp INTEGER,
            atk INTEGER,
            def INTEGER,
            res INTEGER,
            cost INTEGER,
            block INTEGER,
            redeploy_time TEXT,
            attack_interval TEXT,
            sex TEXT,
            faction TEXT,
            tags TEXT,
            sort_id INTEGER
        )
        """
    )
    cur.execute("CREATE INDEX idx_profession ON operators_6star(profession)")
    cur.execute("CREATE INDEX idx_subprofession ON operators_6star(subprofession)")
    cur.execute("CREATE INDEX idx_release_date ON operators_6star(release_date_cn)")
    cur.execute("CREATE INDEX idx_limited ON operators_6star(is_limited)")
    cur.execute("CREATE INDEX idx_position ON operators_6star(position)")

    cols = [
        "release_rank",
        "name_zh",
        "name_en",
        "char_id",
        "profession",
        "subprofession",
        "position",
        "release_time_cn",
        "release_date_cn",
        "release_event",
        "is_limited",
        "obtain_method",
        "hp",
        "atk",
        "def",
        "res",
        "cost",
        "block",
        "redeploy_time",
        "attack_interval",
        "sex",
        "faction",
        "tags",
        "sort_id",
    ]
    placeholders = ",".join("?" for _ in cols)
    cur.executemany(
        f"INSERT INTO operators_6star ({','.join(cols)}) VALUES ({placeholders})",
        [tuple(r[c] for c in cols) for r in records],
    )
    conn.commit()
    conn.close()


def main() -> None:
    op_html = (RAW_DIR / "prts_operator_list.html").read_text(encoding="utf-8")
    rel_html = (RAW_DIR / "prts_release_dates.html").read_text(encoding="utf-8")

    op_map = parse_operator_list(op_html)
    rel_rows = parse_release_dates(rel_html)

    six_star_list = [op for op in op_map.values() if op["rarity"] == 6]
    rel_six_map = {r["name_zh"]: r for r in rel_rows if r["rarity"] == 6}

    print(f"Total operators in 干员一览: {len(op_map)}, 6-star: {len(six_star_list)}")
    print(f"Total rows in 干员上线时间一览: {len(rel_rows)}, 6-star rows: {len(rel_six_map)}")

    missing_in_rel = sorted(set(op["name_zh"] for op in six_star_list) - set(rel_six_map))
    extra_in_rel = sorted(set(rel_six_map) - set(op["name_zh"] for op in six_star_list))
    if missing_in_rel:
        print("6-star in 干员一览 but missing in 上线时间一览:", missing_in_rel)
    if extra_in_rel:
        print("6-star in 上线时间一览 but missing in 干员一览:", extra_in_rel)

    merged: list[dict[str, Any]] = []
    for op in six_star_list:
        rel = rel_six_map.get(op["name_zh"], {})
        obtain = op["obtain_method"] or rel.get("main_obtain", "")
        is_limited = 1 if ("限定" in obtain or "联动" in obtain) else 0
        merged.append(
            {
                **op,
                "release_time_cn": rel.get("release_time_cn", "9999-12-31 00:00"),
                "release_date_cn": rel.get("release_date_cn", "9999-12-31"),
                "release_event": rel.get("release_event", ""),
                "table_order": rel.get("table_order", 999999),
                "is_limited": is_limited,
            }
        )

    # Sort chronologically by CN release timestamp, then PRTS table order, then sort_id
    merged.sort(key=lambda r: (r["release_time_cn"], r["table_order"], r["sort_id"]))

    for idx, rec in enumerate(merged, start=1):
        rec["release_rank"] = idx

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    csv_cols = [
        "release_rank",
        "name_zh",
        "name_en",
        "char_id",
        "profession",
        "subprofession",
        "position",
        "release_time_cn",
        "release_date_cn",
        "release_event",
        "is_limited",
        "obtain_method",
        "hp",
        "atk",
        "def",
        "res",
        "cost",
        "block",
        "redeploy_time",
        "attack_interval",
        "sex",
        "faction",
        "tags",
        "sort_id",
    ]
    csv_path = DATA_DIR / "operators_6star.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=csv_cols)
        writer.writeheader()
        for rec in merged:
            writer.writerow({c: rec[c] for c in csv_cols})

    json_path = DATA_DIR / "operators_6star.json"
    json_path.write_text(
        json.dumps([{c: rec[c] for c in csv_cols} for rec in merged], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    db_path = DATA_DIR / "arknights_6star.db"
    build_sqlite(merged, db_path)

    print(f"Wrote {len(merged)} 6-star operators to {csv_path}, {json_path}, and {db_path}")
    print("\nFirst 15 6-star operators:")
    for r in merged[:15]:
        print(f"  #{r['release_rank']:3d} | {r['release_date_cn']} | {r['name_zh']:10s} | {r['profession']}/{r['subprofession']}")
    print("\nRanks 55-65 6-star operators:")
    for r in merged[54:65]:
        print(f"  #{r['release_rank']:3d} | {r['release_date_cn']} | {r['name_zh']:10s} | {r['profession']}/{r['subprofession']}")
    print("\nLast 10 6-star operators:")
    for r in merged[-10:]:
        print(f"  #{r['release_rank']:3d} | {r['release_date_cn']} | {r['name_zh']:10s} | {r['profession']}/{r['subprofession']}")


if __name__ == "__main__":
    main()
