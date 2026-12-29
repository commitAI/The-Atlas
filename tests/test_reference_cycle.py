import tempfile
import unittest
from pathlib import Path

from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.reference_cycle import run_reference_cycle
from atlas_research_core.research_commons import ResearchCommons


class ReferenceResearchCycleTests(unittest.TestCase):
    def test_complete_cycle_persists_attribution_artifact_and_chain_across_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db_path = root / "commons.sqlite"
            artifact_dir = root / "artifacts"

            result = run_reference_cycle(db_path, artifact_dir, run_id="test-cycle")

            self.assertEqual(result["record_count"], 9)
            self.assertGreaterEqual(len(result["contributors"]), 3)
            self.assertTrue(result["artifact_verified"])
            self.assertTrue(result["chain"]["valid"])
            self.assertIsNone(result["scientific_result"])

            # Re-open the database to prove the cycle is durable across process restart.
            commons = ResearchCommons(db_path)
            persisted = commons.list(limit=100)["records"]
            cycle = [item["record"] for item in persisted
                     if item["record"]["record_id"].startswith("reference-test-cycle-")]
            self.assertEqual(len(cycle), 9)
            self.assertEqual({item["record_type"] for item in cycle},
                             {"question", "hypothesis", "critique", "protocol",
                              "execution", "observation", "analysis", "synthesis", "decision"})
            self.assertEqual(len({item["provenance"]["contributor"] for item in cycle}), 5)
            self.assertTrue(any(item["record_type"] == "critique" for item in cycle))
            self.assertTrue(any(item["record_type"] == "observation"
                                and item["content"]["difference"] == 0.0 for item in cycle))

            execution = next(item for item in cycle if item["record_type"] == "execution")
            digest = execution["content"]["artifact"]["sha256"]
            self.assertEqual(FileArtifactStore(artifact_dir).get(digest)[:1], b"{")
            self.assertTrue(commons.verify_chain()["valid"])

    def test_same_run_id_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = run_reference_cycle(root / "commons.sqlite", root / "artifacts", run_id="repeat")
            second = run_reference_cycle(root / "commons.sqlite", root / "artifacts", run_id="repeat")
            self.assertEqual(first["record_ids"], second["record_ids"])
            self.assertEqual(second["chain"]["records_checked"], 9)


if __name__ == "__main__":
    unittest.main()
