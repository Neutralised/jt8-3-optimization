"""CLI helper to query the SQLite 6-star operator database."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "arknights_6star.db"


def main() -> None:
    parser = argparse.ArgumentParser(description="Query Arknights 6-star operator SQLite DB.")
    parser.add_argument("--profession", help="Filter by profession (e.g. 狙击, 医疗, 先锋)")
    parser.add_argument("--subprofession", help="Filter by subprofession")
    parser.add_argument("--max-rank", type=int, help="Maximum release_rank (e.g. 60)")
    parser.add_argument("--limited", type=int, choices=[0, 1], help="Filter by is_limited (0 or 1)")
    parser.add_argument("--sql", help="Run a custom SELECT SQL query")
    args = parser.parse_args()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if args.sql:
        if not args.sql.strip().lower().startswith("select"):
            raise SystemExit("Only SELECT queries are allowed.")
        rows = cur.execute(args.sql).fetchall()
    else:
        clauses = []
        params = []
        if args.profession:
            clauses.append("profession = ?")
            params.append(args.profession)
        if args.subprofession:
            clauses.append("subprofession = ?")
            params.append(args.subprofession)
        if args.max_rank is not None:
            clauses.append("release_rank <= ?")
            params.append(args.max_rank)
        if args.limited is not None:
            clauses.append("is_limited = ?")
            params.append(args.limited)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT release_rank, release_date_cn, name_zh, name_en,
                   profession, subprofession, position, cost, block, is_limited
            FROM operators_6star
            {where}
            ORDER BY release_rank ASC
        """
        rows = cur.execute(sql, params).fetchall()

    if not rows:
        print("No matching rows.")
        return
    headers = rows[0].keys()
    print(" | ".join(headers))
    print("-" * 100)
    for row in rows:
        print(" | ".join(str(row[h]) for h in headers))
    print(f"\nTotal rows: {len(rows)}")
    conn.close()


if __name__ == "__main__":
    main()
