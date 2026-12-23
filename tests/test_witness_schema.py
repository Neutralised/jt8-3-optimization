"""Validation tests for witness records and project data integrity."""

from __future__ import annotations

import json
import re
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WITNESS_DIR = ROOT / "data" / "witnesses"
SCHEMA_PATH = WITNESS_DIR / "schema.json"
DB_PATH = ROOT / "data" / "processed" / "arknights_6star.db"

REQUIRED_KEYS = {
    "id",
    "operators",
    "stage",
    "perfect_clear",
    "potential_requirement",
    "rng_level",
    "video_url",
    "submitted_by",
    "verified_by",
    "verified_at",
}


class WitnessSchemaTest(unittest.TestCase):
    def test_schema_is_valid_json(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(schema["type"], "object")
        self.assertTrue(REQUIRED_KEYS.issubset(set(schema["required"])))

    def test_witness_records_conform(self) -> None:
        valid_roster: set[str] | None = None
        if DB_PATH.exists():
            conn = sqlite3.connect(DB_PATH)
            valid_roster = {
                row[0] for row in conn.execute("SELECT name_zh FROM operators_6star").fetchall()
            }
            conn.close()

        witness_files = sorted(
            p for p in WITNESS_DIR.glob("*.json") if p.name != "schema.json"
        )
        seen_ids: set[str] = set()
        for path in witness_files:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(REQUIRED_KEYS.issubset(data.keys()), f"Missing keys in {path.name}")
            self.assertRegex(data["id"], r"^W-[0-9]{4,}$")
            self.assertNotIn(data["id"], seen_ids, f"Duplicate witness id {data['id']}")
            seen_ids.add(data["id"])
            self.assertEqual(data["stage"], "JT8-3")
            self.assertIs(data["perfect_clear"], True)
            self.assertIn(data["potential_requirement"], {"P1", "P2", "P3", "P4", "P5", "P6"})
            self.assertIn(data["rng_level"], {"deterministic", "low", "high"})
            self.assertTrue(re.match(r"^https?://", data["video_url"]))
            self.assertRegex(data["verified_at"], r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
            ops = data["operators"]
            self.assertIsInstance(ops, list)
            self.assertGreaterEqual(len(ops), 1)
            self.assertLessEqual(len(ops), 12)
            self.assertEqual(len(ops), len(set(ops)), f"Duplicate operators in {path.name}")
            if valid_roster is not None:
                unknown = set(ops) - valid_roster
                self.assertFalse(unknown, f"Unknown 6-star operators in {path.name}: {unknown}")


if __name__ == "__main__":
    unittest.main()
