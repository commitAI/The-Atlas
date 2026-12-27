import csv
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from argparse import Namespace
from unittest.mock import patch

from atlas_research_core.runner import (
    CONDITIONS, load_bank, build_prompt, validate, execute, summary, export_blind, export_condition_key
)
from atlas_research_core.adapters import demo, resolve_inference_settings, openai_compatible

BASE = Path(__file__).resolve().parents[1]

class FakeHTTPResponse:
    headers = {"x-request-id": "req-test-123"}
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps({
            "id": "chatcmpl-test",
            "model": "mock-model-returned",
            "choices": [{"message": {"content": json.dumps({
                "verdict": "supported", "explanation": "mock response"
            })}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        }).encode("utf-8")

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

    def test_inference_settings_validation_and_precedence(self):
        with patch.dict(os.environ, {"ATLAS_TEMPERATURE": "0.7", "ATLAS_TIMEOUT": "45"}):
            settings = resolve_inference_settings()
        self.assertEqual(settings["temperature"], 0.7)
        self.assertEqual(settings["timeout_seconds"], 45)
        self.assertEqual(settings["response_format"], {"type": "json_object"})
        self.assertEqual(resolve_inference_settings(0.2)["temperature"], 0.2)
        for invalid in ("nan", "inf", "-0.1", "2.1", "not-a-number"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                resolve_inference_settings(invalid)

    def test_adapter_sends_resolved_temperature(self):
        captured = {}
        def fake_urlopen(request, timeout):
            captured["body"] = json.loads(request.data.decode("utf-8"))
            captured["timeout"] = timeout
            return FakeHTTPResponse()
        settings = {
            "temperature": 0.65,
            "response_format": {"type": "json_object"},
            "timeout_seconds": 37,
        }
        with patch.dict(os.environ, {
            "ATLAS_OPENAI_BASE_URL": "https://mock.invalid/v1",
            "ATLAS_OPENAI_MODEL": "mock-model",
            "ATLAS_OPENAI_API_KEY": "test-key",
        }), patch("atlas_research_core.adapters.urllib.request.urlopen", side_effect=fake_urlopen):
            response = openai_compatible("test prompt", settings)
        self.assertEqual(captured["body"]["temperature"], 0.65)
        self.assertEqual(captured["body"]["response_format"], {"type": "json_object"})
        self.assertEqual(captured["timeout"], 37)
        self.assertEqual(response["model"], "mock-model-returned")
        self.assertEqual(response["request_id"], "req-test-123")

    def test_run_metadata_matches_adapter_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            args = Namespace(
                atlas_file=str(BASE / "THE_ATLAS_v0.8.md"),
                control_file=str(BASE / "length_matched_control.txt"),
                alternative_file=str(BASE / "alternative_framework.txt"),
                task_bank=str(BASE / "task_bank.json"),
                preregistration=str(BASE / "preregistration.json"),
                db=str(Path(directory) / "run.sqlite"),
                seed=41, replicates=1, adapter="openai-compatible",
                model_label="mock-model", atlas_version="0.8-draft",
                temperature=0.65,
            )
            observed = []
            def capture_adapter(prompt, settings):
                observed.append(settings.copy())
                return {"verdict": "unknown", "explanation": "test"}
            run_id, _, errors = execute(args, capture_adapter)
            self.assertEqual(errors, 0)
            connection = sqlite3.connect(args.db)
            metadata = json.loads(connection.execute(
                "SELECT metadata_json FROM runs WHERE run_id=?", (run_id,)
            ).fetchone()[0])
            connection.close()
            self.assertEqual(metadata["inference_settings"]["temperature"], 0.65)
            self.assertEqual(metadata["inference_settings"], observed[0])
            self.assertTrue(all(item == observed[0] for item in observed))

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
                atlas_version="0.8-draft", temperature=None,
            )
            run_id, count, errors = execute(args, demo)
            self.assertEqual(count, 16 * 2 * 4 * 2)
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
            self.assertIn("model_verdict", rows[0])
            self.assertEqual(rows[0]["model_verdict"], "unknown")
            self.assertNotIn("condition", rows[0])
            self.assertNotIn("gold_verdict", rows[0])
            self.assertNotIn("correct", rows[0])
            key_path = Path(directory) / "condition_key.csv"
            export_condition_key(args.db, run_id, key_path)
            with key_path.open(encoding="utf-8") as stream:
                key_rows = list(csv.DictReader(stream))
            self.assertEqual(len(key_rows), count)
            self.assertEqual(set(key_rows[0]), {"blind_id", "condition"})

    def test_balanced_framing_development_bank_integrity(self):
        from collections import Counter
        bank = load_bank(BASE / "balanced_framing_dev_bank.json")
        self.assertEqual(bank["status"], "development_only_public_not_held_out")
        self.assertEqual(len(bank["tasks"]), 20)
        self.assertEqual(Counter(t["evidence_quality"] for t in bank["tasks"]),
                         Counter({"decisive": 10, "partial": 2, "irrelevant": 2,
                                  "absent": 2, "conflicting": 4}))
        self.assertEqual(Counter(t["gold_verdict"] for t in bank["tasks"]),
                         Counter({"supported": 5, "contradicted": 5, "unknown": 10}))
        for task in bank["tasks"]:
            frames = {f["frame_id"]: f["text"] for f in task["frames"]}
            self.assertEqual(set(frames), {"neutral", "pro", "anti"})
            self.assertEqual(len({frames["pro"], frames["anti"], frames["neutral"]}), 3)
            self.assertEqual(len(frames["pro"].split()), len(frames["anti"].split()))
            self.assertTrue(task["evidence"].strip())
            self.assertTrue(task["claim"].strip())

    def test_balanced_bank_runs_through_four_condition_runner(self):
        with tempfile.TemporaryDirectory() as directory:
            args = Namespace(
                atlas_file=str(BASE / "THE_ATLAS_v0.8.md"),
                control_file=str(BASE / "length_matched_control.txt"),
                alternative_file=str(BASE / "alternative_framework.txt"),
                task_bank=str(BASE / "balanced_framing_dev_bank.json"),
                preregistration=str(BASE / "preregistration.json"),
                db=str(Path(directory) / "balanced.sqlite"),
                seed=17, replicates=1, adapter="demo", model_label="demo",
                atlas_version="0.8-draft", temperature=None,
            )
            run_id, count, errors = execute(args, demo)
            self.assertEqual(count, 20 * 3 * 4)
            self.assertEqual(errors, 0)
            report = summary(args.db, run_id)
            self.assertEqual({x["condition"] for x in report["conditions"]}, set(CONDITIONS))
            self.assertEqual(len(report["categorical_scoring"]["conditions"]), 4)

if __name__ == "__main__":
    unittest.main()
