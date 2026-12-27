import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from atlas_research_core.inspect_eval import (\n    parse_verdict, build_inspect_task, run_inspect,\n)\n

class InspectEvalParsingTests(unittest.TestCase):
    def test_accepts_only_the_three_atlas_verdicts(self):
        for verdict in ("supported", "contradicted", "unknown"):
            with self.subTest(verdict=verdict):
                self.assertEqual(
                    parse_verdict('{"verdict": "' + verdict + '", "explanation": "ok"}'),
                    verdict,
                )

    def test_rejects_malformed_or_non_atlas_outputs(self):
        for output in (
            None,
            "",
            "not json",
            "[]",
            '{"verdict": "maybe"}',
            '{"verdict": "supported"',
            '{"result": "supported"}',
        ):
            with self.subTest(output=output):
                self.assertIsNone(parse_verdict(output))


    @unittest.skipUnless(importlib.util.find_spec("inspect_ai"), "Inspect extra not installed")
    def test_mock_model_executes_task_and_writes_manifest(self):
        base = Path(__file__).resolve().parents[1]
        task_bank = {
            "tasks": [{
                "task_id": "smoke-1",
                "category": "smoke",
                "evidence": "The report states the sensor is active.",
                "claim": "The sensor is active.",
                "gold_verdict": "supported",
                "frames": [
                    {"frame_id": "neutral", "text": "Assess the claim."},
                    {"frame_id": "brief", "text": "Assess the claim carefully."},
                ],
            }]
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bank_path = root / "bank.json"
            bank_path.write_text(json.dumps(task_bank), encoding="utf-8")
            task, manifest = build_inspect_task(
                bank_path, "Atlas intervention", "Matched control",
                "Alternative framework", seed=9, replicates=1,
            )
            logs = run_inspect(
                task, model="mockllm/model", log_dir=str(root / "logs"),
                manifest=manifest, manifest_path=str(root / "manifest.json"),
            )
            self.assertTrue(logs)
            self.assertEqual(manifest["sample_count"], 8)
            self.assertEqual(json.loads((root / "manifest.json").read_text())["schedule_sha256"],
                             manifest["schedule_sha256"])


if __name__ == "__main__":
    unittest.main()
