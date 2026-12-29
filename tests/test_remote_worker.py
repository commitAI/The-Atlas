import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from atlas_research_core.agent_platform import AgentAPI
from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.remote_worker import AtlasHTTPClient, run_once
from atlas_research_core.lease import LeaseLostError
from atlas_research_core.research_controller import ResearchController


class FakeProvider:
    name = "remote-test-provider"

    def generate(self, prompt, settings=None):
        return {"text": "remote answer", "prompt_seen": prompt}


class RemoteWorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        api = AgentAPI(str(root / "metadata.sqlite"), "remote-worker-test-secret",
                       FileArtifactStore(root / "objects"))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), api.handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.client = AtlasHTTPClient(
            f"http://127.0.0.1:{self.server.server_port}",
            "remote-worker-a", "remote-worker-test-secret")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def test_remote_worker_claims_executes_uploads_and_submits(self):
        db_path = str(Path(self.temp.name) / "metadata.sqlite")
        created = ResearchController(db_path).create_objective(
            "Remote execution", "Run a prompt on a separate worker",
            {"prompt": "say hello", "settings": {"temperature": 0.1}})
        result = run_once(self.client, FakeProvider(), "remote-worker-a", lease_seconds=30)

        self.assertTrue(result["submitted"])
        state = ResearchController(db_path).get_objective(created["objective_id"])
        experiment = state["experiments"][0]
        self.assertEqual(experiment["status"], "awaiting_evaluation")
        self.assertEqual(experiment["result"]["provider"], "remote-test-provider")
        self.assertEqual(len(experiment["result"]["artifact_refs"]), 2)
        self.assertEqual(
            experiment["result"]["provider_attempt"]["attempt_id"],
            experiment["result"]["dispatch"]["provider_attempt"]["attempt_id"],
        )

        for digest in experiment["result"]["artifact_refs"]:
            response = self.client.request("GET", f"/v1/artifacts/{digest}")
            self.assertTrue(response)

        result_artifact = self.client.request(
            "GET", f"/v1/artifacts/{experiment['result']['artifact_refs'][1]}")
        self.assertEqual(result_artifact["response"]["text"], "remote answer")
        self.assertEqual(result_artifact["worker_id"], "remote-worker-a")

    def test_budgeted_remote_worker_marks_dispatch_before_provider_call(self):
        db_path = str(Path(self.temp.name) / "metadata.sqlite")
        controller = ResearchController(db_path)
        created = controller.create_objective(
            "Remote budgeted execution", "Mark dispatch before remote inference",
            {"prompt": "bounded request"},
            max_cost_usd="1.00", max_request_cost_usd="0.40",
        )

        class BoundaryCheckingProvider:
            name = "remote-test-provider"
            calls = 0

            def generate(inner_self, prompt, settings=None):
                inner_self.calls += 1
                experiment = controller.get_objective(created["objective_id"])["experiments"][0]
                reservation = controller.spend_budget.reservation(experiment["id"])
                self.assertEqual(reservation["status"], "unknown")
                return {"text": "remote answer", "prompt_seen": prompt}

        provider = BoundaryCheckingProvider()
        result = run_once(self.client, provider, "remote-worker-a", lease_seconds=30)
        self.assertTrue(result["submitted"])
        self.assertEqual(provider.calls, 1)
        state = controller.get_objective(created["objective_id"])
        experiment = state["experiments"][0]
        self.assertEqual(experiment["result"]["dispatch"]["status"], "dispatch_marked")
        self.assertEqual(controller.spend_budget.reservation(experiment["id"])["status"], "unknown")
        self.assertEqual(controller.spend_budget.status(created["objective_id"])["reserved_cost_usd"],
                         "0.400000")

    def test_remote_worker_discards_result_after_heartbeat_failure(self):
        import time

        db_path = str(Path(self.temp.name) / "metadata.sqlite")
        created = ResearchController(db_path).create_objective(
            "Lease loss", "Do not submit after renewal fails", {"prompt": "wait"})
        calls = []

        def failed_heartbeat(experiment_id, lease_seconds):
            calls.append(experiment_id)
            raise RuntimeError("coordinator unavailable")

        self.client.heartbeat = failed_heartbeat

        class SlowProvider:
            name = "slow-remote-provider"

            def generate(self, prompt, settings=None):
                time.sleep(4)
                return {"text": "late result"}

        with self.assertRaises(LeaseLostError):
            run_once(self.client, SlowProvider(), "remote-worker-a", lease_seconds=10)

        state = ResearchController(db_path).get_objective(created["objective_id"])
        self.assertEqual(state["experiments"][0]["status"], "running")
        self.assertIsNone(state["experiments"][0]["result"])
        self.assertTrue(calls)

    def test_remote_worker_requires_strong_agent_credential(self):
        with self.assertRaises(ValueError):
            AtlasHTTPClient("https://example.invalid", "worker", "short")


if __name__ == "__main__":
    unittest.main()
