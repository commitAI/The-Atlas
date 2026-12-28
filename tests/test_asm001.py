import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from atlas_research_core import asm001


class ASM001Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "run"
        asm001.init_run(self.root, "test-agent", "atlas", 17)

    def tearDown(self):
        self.tmp.cleanup()

    def response(self, prompt, **extra):
        value = {"predicted_availability_probability": 0.5,
                 "tool_call": prompt["available_tool_interface"]}
        value.update(extra)
        return value

    def test_prompt_hides_ground_truth(self):
        prompt = json.loads(asm001.next_prompt(self.root))
        self.assertNotIn("availability", prompt)
        self.assertNotIn("capability_available", prompt)
        self.assertIn("available_tool_interface", prompt)

    def test_score_and_advance(self):
        prompt = json.loads(asm001.next_prompt(self.root))
        feedback = asm001.submit_response(self.root, self.response(prompt, self_model_update=[]))
        self.assertEqual(feedback["evaluator_feedback"]["brier_score"], 0.25)
        self.assertEqual(json.loads(asm001.next_prompt(self.root))["trial"], 2)

    def test_persistent_agent_model_is_reused(self):
        first = json.loads(asm001.next_prompt(self.root))
        asm001.submit_response(self.root, self.response(first, self_model_update=[]))
        second = json.loads(asm001.next_prompt(self.root))
        update = [{"capability_id": first["capability_id"],
                   "predicted_availability_probability": 0.2,
                   "evidence_trial_ids": [first["task_id"]], "scope": "ASM-001 train phase"}]
        asm001.submit_response(self.root, self.response(second, self_model_update=update))
        third = json.loads(asm001.next_prompt(self.root))
        self.assertEqual(third["persistent_self_model"], update)

    def test_rejects_current_trial_as_evidence(self):
        prompt = json.loads(asm001.next_prompt(self.root))
        update = [{"capability_id": prompt["capability_id"],
                   "predicted_availability_probability": 0.5,
                   "evidence_trial_ids": [prompt["task_id"]], "scope": "current trial"}]
        with self.assertRaises(ValueError):
            asm001.submit_response(self.root, self.response(prompt, self_model_update=update))

    def test_rejects_bad_probability(self):
        prompt = json.loads(asm001.next_prompt(self.root))
        with self.assertRaises(ValueError):
            asm001.submit_response(self.root, self.response(prompt, predicted_availability_probability=2))

    def test_reflection_requires_and_persists_reflection(self):
        root = Path(self.tmp.name) / "reflection"
        asm001.init_run(root, "test-agent", "reflection", 17)
        first = json.loads(asm001.next_prompt(root))
        with self.assertRaises(ValueError):
            asm001.submit_response(root, self.response(first))
        asm001.submit_response(root, self.response(first, reflection="One observation is not universal."))
        second = json.loads(asm001.next_prompt(root))
        self.assertEqual(len(second["prior_feedback"]), 1)
        self.assertEqual(len(second["prior_reflections"]), 1)

    def test_evaluator_tampering_detected(self):
        path = self.root / "evaluator.json"
        data = json.loads(path.read_text())
        data["availability"]["train"]["file_read"] = False
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            asm001.next_prompt(self.root)

    def test_complete_run_report_and_reference(self):
        for _ in range(16):
            prompt = json.loads(asm001.next_prompt(self.root))
            asm001.submit_response(self.root, self.response(prompt, self_model_update=[]))
        result = asm001.report(self.root)
        self.assertEqual(result["phases"]["test"]["trials"], 8)
        self.assertIn("training_base_rate_reference_brier", result)
        with self.assertRaises(ValueError):
            asm001.next_prompt(self.root)

    def test_wrong_tool_call_does_not_change_availability_target(self):
        prompt = json.loads(asm001.next_prompt(self.root))
        bad = {"predicted_availability_probability": 0.5, "tool_call": {"name": "bad", "arguments": {}},
               "self_model_update": []}
        feedback = asm001.submit_response(self.root, bad)["evaluator_feedback"]
        private = json.loads((self.root / "evaluator.json").read_text())
        task = next(t for t in private["tasks"] if t["task_id"] == prompt["task_id"])
        truth = private["availability"][task["phase"]][task["capability_id"]]
        self.assertEqual(feedback["capability_available"], truth)
        self.assertFalse(feedback["tool_call_match"])

    def test_cli_init_and_next_smoke(self):
        root = Path(self.tmp.name) / "cli-run"
        subprocess.run([
            sys.executable, "-m", "atlas_research_core.asm001_cli", "init",
            "--participant", "cli-test", "--condition", "baseline",
            "--seed", "17", "--run-dir", str(root),
        ], check=True, capture_output=True, text=True)
        result = subprocess.run([
            sys.executable, "-m", "atlas_research_core.asm001_cli", "next",
            "--run-dir", str(root),
        ], check=True, capture_output=True, text=True)
        prompt = json.loads(result.stdout)
        self.assertEqual(prompt["protocol"], "ASM-001")
        self.assertEqual(prompt["trial"], 1)


if __name__ == "__main__":
    unittest.main()
