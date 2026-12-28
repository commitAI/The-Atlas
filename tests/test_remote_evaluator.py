import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from atlas_research_core.agent_platform import AgentAPI
from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.remote_evaluator import evaluate_once
from atlas_research_core.remote_worker import AtlasHTTPClient, run_once
from atlas_research_core.research_controller import ResearchController


class Provider:
    name = "test-provider"
    def generate(self, prompt, settings=None):
        return {"answer": "test response"}


class Evaluator:
    name = "test-evaluator"
    def evaluate(self, experiment, objective):
        return {
            "decision": "iterate",
            "evidence": {"worker_id": experiment["worker_id"], "objective_id": objective["id"]},
            "next_experiment": {"prompt": "follow-up"},
        }


class RemoteEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        tokens = {
            "worker-a": {"token": "worker-secret-123456", "roles": ["worker", "reader"]},
            "evaluator-a": {"token": "evaluator-secret-123456", "roles": ["evaluator", "reader"]},
        }
        api = AgentAPI(str(root / "metadata.sqlite"), tokens, FileArtifactStore(root / "objects"))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), api.handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        base = f"http://127.0.0.1:{self.server.server_port}"
        self.worker = AtlasHTTPClient(base, "worker-a", "worker-secret-123456")
        self.evaluator = AtlasHTTPClient(base, "evaluator-a", "evaluator-secret-123456")
        self.db_path = str(root / "metadata.sqlite")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def test_remote_evaluator_creates_next_experiment(self):
        created = ResearchController(self.db_path).create_objective(
            "Evaluator integration", "Evaluate a worker result", {"prompt": "baseline"})
        run_once(self.worker, Provider(), "worker-a", lease_seconds=30)
        pending = self.evaluator.request("GET", "/v1/research/evaluations/pending")
        self.assertEqual(len(pending["experiments"]), 1)
        result = evaluate_once(self.evaluator, Evaluator())
        self.assertEqual(result["decision"], "iterate")
        state = ResearchController(self.db_path).get_objective(created["objective_id"])
        self.assertEqual(len(state["experiments"]), 2)
        self.assertEqual(state["experiments"][0]["evaluation"]["evaluator_id"], "evaluator-a")
        self.assertEqual(state["experiments"][1]["status"], "queued")

    def test_pending_queue_rejects_worker_role(self):
        with self.assertRaises(RuntimeError):
            self.worker.request("GET", "/v1/research/evaluations/pending")

    def test_invalid_evaluator_output_is_not_submitted(self):
        class Invalid:
            name = "invalid"
            def evaluate(self, experiment, objective):
                return {"decision": "maybe", "evidence": {}}
        created = ResearchController(self.db_path).create_objective(
            "Invalid evaluation", "Reject malformed decision", {"prompt": "baseline"})
        run_once(self.worker, Provider(), "worker-a", lease_seconds=30)
        with self.assertRaises(ValueError):
            evaluate_once(self.evaluator, Invalid())
        state = ResearchController(self.db_path).get_objective(created["objective_id"])
        self.assertEqual(state["experiments"][0]["status"], "awaiting_evaluation")


if __name__ == "__main__":
    unittest.main()
