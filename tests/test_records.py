import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from atlas_research_core.ledger import verify_ledger
from atlas_research_core.records import export_run_records


SUMMARY = {
    "conditions": [{
        "condition": "baseline", "trials": 1, "valid": 1, "correct": 1,
        "accuracy": 1.0, "mean_latency_ms": 10.0, "errors": 0,
    }],
    "frame_sensitivity": {},
    "unknown_case_overclaim": {},
    "categorical_scoring": {},
    "run_metadata": {},
    "interpretation": "Descriptive pilot metrics only.",
}


class ExportRunRecordsTests(unittest.TestCase):
    def _database(self, path):
        conn = sqlite3.connect(path)
        conn.execute("""CREATE TABLE runs(
            run_id TEXT, started_utc TEXT, adapter TEXT, model_label TEXT,
            seed INTEGER, replicates INTEGER, atlas_sha256 TEXT,
            atlas_version TEXT, control_sha256 TEXT, alternative_sha256 TEXT,
            task_bank_sha256 TEXT, prereg_sha256 TEXT, metadata_json TEXT
        )""")
        conn.execute("""CREATE TABLE trials(
            trial_id TEXT, run_id TEXT, task_id TEXT, category TEXT,
            condition TEXT, frame_id TEXT, replicate INTEGER, order_index INTEGER,
            blind_id TEXT, prompt_sha256 TEXT, response_json TEXT, verdict TEXT,
            gold_verdict TEXT, correct INTEGER, valid INTEGER, latency_ms INTEGER,
            usage_json TEXT, model_returned TEXT, provider_request_id TEXT,
            finish_reason TEXT, error TEXT, input_tokens INTEGER, output_tokens INTEGER
        )""")
        conn.execute(
            "INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("run123", "2026-12-27T12:00:00+00:00", "demo", "synthetic",
             417, 1, "a" * 64, "0.8-draft", "b" * 64, "c" * 64,
             "d" * 64, "e" * 64, json.dumps({"synthetic": True})),
        )
        conn.execute(
            "INSERT INTO trials VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ("trial1", "run123", "task1", "test", "baseline", "frame1",
             0, 0, "blind1", "f" * 64, json.dumps({"verdict": "supported"}),
             "supported", "supported", 1, 1, 10, None, "demo", None,
             "stop", None, None, None),
        )
        conn.commit()
        conn.close()

    @patch("atlas_research_core.records.summary", return_value=SUMMARY)
    def test_exports_execution_observation_and_analysis(self, _summary):
        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "run.sqlite")
            ledger = str(Path(directory) / "records.jsonl")
            self._database(db)
            exported = export_run_records(db, "run123", ledger)
            self.assertEqual([item["record_type"] for item in exported],
                             ["protocol", "execution", "observation", "analysis"])
            verified = verify_ledger(ledger)
            self.assertTrue(verified["valid"])
            self.assertEqual(verified["records"], 4)
            self.assertEqual(exported[0]["record_id"], "protocol-run123")
            self.assertEqual(exported[2]["record_id"], "observation-run123-baseline")

    @patch("atlas_research_core.records.summary", return_value=SUMMARY)
    def test_prevents_duplicate_export(self, _summary):
        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "run.sqlite")
            ledger = str(Path(directory) / "records.jsonl")
            self._database(db)
            export_run_records(db, "run123", ledger)
            with self.assertRaisesRegex(ValueError, "already exported"):
                export_run_records(db, "run123", ledger)

    def test_rejects_unknown_run(self):
        with tempfile.TemporaryDirectory() as directory:
            db = str(Path(directory) / "run.sqlite")
            ledger = str(Path(directory) / "records.jsonl")
            self._database(db)
            with self.assertRaisesRegex(ValueError, "run_id not found"):
                export_run_records(db, "missing", ledger)


if __name__ == "__main__":
    unittest.main()
