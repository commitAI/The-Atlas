import tempfile
import unittest
from pathlib import Path

from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.research_commons import ResearchCommons
from atlas_research_core.research_controller import ResearchController
from atlas_research_core.research_contributions import (
    build_execution_contribution, publish_pending_contributions,
)


class FailingCommons:
    def append(self, *_args, **_kwargs):
        raise OSError("simulated commons write failure")


class ContributionOutboxTests(unittest.TestCase):
    def test_pending_contribution_recovers_and_retry_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "outbox", "test recovery", {"prompt": "run"},
            )
            experiment = controller.claim("worker-a")
            details = controller.get_experiment(experiment["id"])
            artifact = FileArtifactStore(root / "artifacts").put(b"evidence")
            result = {"execution_status": "completed", "artifact_refs": [artifact["sha256"]]}
            commons = ResearchCommons(root / "research.sqlite")
            contribution = build_execution_contribution(commons, details, "worker-a", result)
            controller.submit_result(experiment["id"], "worker-a", result, contribution=contribution)

            failed = publish_pending_contributions(controller, FailingCommons())
            self.assertEqual(len(failed["failed"]), 1)
            self.assertEqual(controller.contribution_status(experiment["id"]), "pending")

            recovered = publish_pending_contributions(controller, commons)
            self.assertEqual(recovered["published"], [experiment["id"]])
            self.assertEqual(controller.contribution_status(experiment["id"]), "published")

            retried = publish_pending_contributions(controller, commons)
            self.assertEqual(retried["published"], [])
            records = [item["record"] for item in commons.list_for_objective(objective["objective_id"])]
            self.assertEqual(sum(record["record_type"] == "execution" for record in records), 1)


if __name__ == "__main__":
    unittest.main()
