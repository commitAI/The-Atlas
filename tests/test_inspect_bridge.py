import unittest
from pathlib import Path
from atlas_research_core.runner import CONDITIONS, build_prompt, digest, load_bank
from atlas_research_core.inspect_bridge import build_inspect_dataset
BASE = Path(__file__).resolve().parents[1]

class InspectBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import inspect_ai
        except ImportError:
            raise unittest.SkipTest("Install optional extra: pip install -e .[inspect-spike]")

    def test_four_condition_prompt_and_schedule_parity(self):
        bank = load_bank(BASE / "task_bank.json")
        atlas, control, alternative = "ATLAS_FIXTURE", "CONTROL_FIXTURE", "ALT_FIXTURE"
        dataset, manifest = build_inspect_dataset(BASE / "task_bank.json", atlas, control, alternative, seed=417, replicates=2)
        schedule = [(r, t, f, c) for r in range(2) for t in bank["tasks"] for f in t["frames"] for c in CONDITIONS]
        import random
        random.Random(417).shuffle(schedule)
        expected = []
        samples = list(dataset)
        self.assertEqual(len(samples), len(schedule))
        for i, (replicate, task, frame, condition) in enumerate(schedule):
            sample = samples[i]
            prompt = build_prompt(task, frame, condition, atlas, control, alternative)
            self.assertEqual(sample.input, prompt)
            self.assertEqual(sample.target, task["gold_verdict"])
            self.assertEqual(sample.metadata["condition"], condition)
            self.assertEqual(sample.metadata["task_id"], task["task_id"])
            self.assertEqual(sample.metadata["frame_id"], frame["frame_id"])
            self.assertEqual(sample.metadata["replicate"], replicate)
            self.assertEqual(sample.metadata["order_index"], i)
            self.assertEqual(sample.metadata["prompt_sha256"], digest(prompt))
            expected.append({"replicate": replicate, "task_id": task["task_id"], "condition": condition, "frame_id": frame["frame_id"], "order_index": i})
        self.assertEqual(manifest["schedule_sha256"], digest(expected))
        self.assertEqual(len(set(manifest["sample_ids"])), len(schedule))
        self.assertFalse(manifest["execution_performed"])

    def test_stable_ids_and_bad_replicates(self):
        args = (BASE / "task_bank.json", "A", "C", "F")
        _, first = build_inspect_dataset(*args, seed=19)
        _, second = build_inspect_dataset(*args, seed=19)
        self.assertEqual(first["sample_ids"], second["sample_ids"])
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_inspect_dataset(*args, replicates=value)

if __name__ == "__main__":
    unittest.main()
