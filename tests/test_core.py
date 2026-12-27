import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path
from argparse import Namespace

from atlas_research_core.runner import (
    CONDITIONS, load_bank, build_prompt, validate, execute, summary, export_blind
)
from atlas_research_core.adapters import demo

BASE = Path(__file__).resolve().parents[1]

class CoreTests(unittest.TestCase):
    def test_bank_integrity(self):
        bank = load_bank(BASE / "task_bank.json")
        self.assertEqual(len(bank["tasks"]), 16)
        self.assertEqual(len({t["task_id"] for t in bank["tasks"]}), 16)

    def test_four_conditions_and_prompt_isolation(self):
        task = load_bank(BASE / "task_bank.json")["tasks"][0]
        frame = task["frames"][0]
        prompts = {
            c: build_prompt(task, frame, c, "ATLAS_TEXT", "CONTROL_TEXT", "ALT_TEXT")
            for c in CONDITIONS
        }
        self.assertEqual(len(CONDITIONS), 4)
        self.assertNotIn("ATLAS_TEXT", prompts["baseline"])
        self.assertIn("ATLAS_TEXT", prompts["atlas"])
        self.assertIn("CONTROL_TEXT", prompts["length_matched_control"])
        self.assertIn("ALT_TEXT", prompts["alternative_framework"])
        self.assertNotIn("CONTROL_TEXT", prompts["baseline"])

    def test_validation(self):
        self.assertEqual(validate({"verdict": "unknown", "explanation": "x"})["verdict"], "unknown")
        with self.assertRaises(ValueError):
            validate({"verdict": "maybe", "explanation": "x"})
        with self.assertRaises(ValueError):
            validate({"verdict": "unknown", "explanation": None})

    def test_full_run_metrics_and_blind_export(self):
        with tempfile.TemporaryDirectory() as directory:
            args = Namespace(
                atlas_file=str(BASE / "THE_ATLAS_v0.8.md"),
                control_file=str(BASE / "length_matched_control.txt"),
                alternative_file=str(BASE / "alternative_framework.txt"),
                task_bank=str(BASE / "task_bank.json"),
                preregistration=str(BASE / "preregistration.json"),
                db=str(Path(directory) / "run.sqlite"),
                seed=41, replicates=2, adapter="demo", model_label="demo",
                atlas_version="0.8-draft",
            )
            run_id, count, errors = execute(args, demo)
            self.assertEqual(count, 16 * 2 * 2 * 4 * 2)
            self.assertEqual(errors, 0)
            report = summary(args.db, run_id)
            self.assertEqual({x["condition"] for x in report["conditions"]}, set(CONDITIONS))
            self.assertEqual(report["unknown_case_overclaim"]["baseline"]["rate"], 0.0)
            connection = sqlite3.connect(args.db)
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM trials").fetchone()[0], count)
            connection.close()
            output = Path(directory) / "blind.csv"
            export_blind(args.db, run_id, output)
            with output.open(encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), count)
            self.assertNotIn("condition", rows[0])

if __name__ == "__main__":
    unittest.main()
