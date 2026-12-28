import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

from atlas_research_core.agent_platform import AgentAPI
from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.research_controller import ResearchController
from atlas_research_core.worker import run_once


class AgentPlatformTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = FileArtifactStore(self.temp.name + "/objects")
        api = AgentAPI(self.temp.name + "/metadata.sqlite", "test-secret", self.store)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), api.handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port)

    def tearDown(self):
        self.conn.close()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path, payload=None, authenticated=True, agent="test-agent"):
        headers = {"Content-Type": "application/json"}
        if authenticated:
            headers.update({"Authorization": "Bearer test-secret", "X-Atlas-Agent": agent})
        body = json.dumps(payload) if payload is not None else None
        self.conn.request(method, path, body=body, headers=headers)
        response = self.conn.getresponse()
        raw = response.read()
        return response.status, json.loads(raw) if response.getheader("Content-Type", "").startswith("application/json") else raw

    def test_task_claim_result_and_cloud_artifact_roundtrip(self):
        status, created = self.request("POST", "/v1/tasks", {
            "title": "Test inference hypothesis",
            "objective": "Check whether the inference is supported.",
            "protocol": {"dataset": "public-test-v1", "max_iterations": 3},
        })
        self.assertEqual(status, 201)
        task_id = created["task_id"]

        status, claimed = self.request("POST", "/v1/tasks/claim", {})
        self.assertEqual(status, 200)
        self.assertEqual(claimed["task"]["id"], task_id)
        self.assertEqual(claimed["task"]["protocol"]["max_iterations"], 3)

        status, completed = self.request("POST", f"/v1/tasks/{task_id}/results", {
            "outcome": "inconclusive", "observations": ["test completed"],
        })
        self.assertEqual(status, 201)
        digest = completed["result_artifact"]

        status, artifact = self.request("GET", f"/v1/artifacts/{digest}")
        self.assertEqual(status, 200)
        self.assertEqual(artifact["outcome"], "inconclusive")

    def test_autonomous_research_iteration_is_created_by_evaluation(self):
        status, created = self.request("POST", "/v1/research/objectives", {
            "title": "Improve benchmark performance",
            "objective": "Reduce a measured error rate without held-out regression.",
            "baseline_spec": {"dataset": "public-v1", "variant": "baseline"},
            "max_iterations": 3,
            "max_experiments": 4,
        })
        self.assertEqual(status, 201)
        objective_id = created["objective_id"]

        status, claimed = self.request("POST", "/v1/research/claim", {})
        self.assertEqual(status, 200)
        experiment = claimed["experiment"]
        self.assertEqual(experiment["kind"], "baseline")

        status, submitted = self.request("POST",
            f"/v1/research/experiments/{experiment['id']}/results",
            {"result": {"score": 0.4, "artifact_refs": []}})
        self.assertEqual(status, 202)

        status, lease = self.request("POST", "/v1/research/evaluations/claim",
                                     {"lease_seconds": 30}, agent="independent-evaluator")
        self.assertEqual(status, 200)
        self.assertEqual(lease["experiment"]["id"], experiment["id"])
        status, evaluated = self.request("POST",
            f"/v1/research/experiments/{experiment['id']}/evaluation",
            {"decision": "iterate",
             "evidence": {"baseline_score": 0.4, "held_out": True},
             "next_experiment": {"dataset": "public-v1", "variant": "candidate-1"}},
            agent="independent-evaluator")
        self.assertEqual(status, 200)
        self.assertIsNotNone(evaluated["next_experiment_id"])

        status, state = self.request("GET", f"/v1/research/objectives/{objective_id}")
        self.assertEqual(status, 200)
        self.assertEqual(len(state["experiments"]), 2)
        self.assertEqual(state["experiments"][1]["parent_id"], experiment["id"])

    def test_research_api_and_worker_share_metadata_database(self):
        status, created = self.request("POST", "/v1/research/objectives", {
            "title": "Shared database", "objective": "Verify worker visibility",
            "baseline_spec": {"prompt": "test"},
        })
        self.assertEqual(status, 201)
        from atlas_research_core.research_controller import ResearchController
        controller = ResearchController(self.temp.name + "/metadata.sqlite")
        class FakeProvider:
            name = "integration-test"
            def generate(self, prompt, settings=None):
                return {"answer": "verified", "prompt": prompt}
        result = run_once(controller, FakeProvider(), self.store, "local-worker")
        self.assertTrue(result["submitted"])
        claimed = controller.get_objective(created["objective_id"])
        self.assertEqual(claimed["experiments"][0]["status"], "awaiting_evaluation")
        digest = claimed["experiments"][0]["result"]["artifact_refs"][1]
        status, artifact = self.request("GET", f"/v1/artifacts/{digest}")
        self.assertEqual(status, 200)
        self.assertEqual(artifact["response"]["answer"], "verified")

    def test_per_agent_tokens_bind_identity_to_credential(self):
        from atlas_research_core.agent_platform import AgentAPI
        api = AgentAPI(self.temp.name + "/scoped.sqlite", {
            "worker-a": {"token": "worker-secret-123456", "roles": ["worker", "reader"]},
            "evaluator-b": {"token": "evaluator-secret-123456", "roles": ["evaluator", "reader"]},
        }, self.store)
        server = ThreadingHTTPServer(("127.0.0.1", 0), api.handler())
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        conn = http.client.HTTPConnection("127.0.0.1", server.server_port)
        try:
            conn.request("GET", "/v1/tasks", headers={
                "Authorization": "Bearer worker-secret-123456",
                "X-Atlas-Agent": "evaluator-b",
            })
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 401)
            conn.request("POST", "/v1/research/claim", body="{}",
                         headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer worker-secret-123456",
                                  "X-Atlas-Agent": "worker-a"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 200)
            conn.request("POST", "/v1/research/claim", body="{}",
                         headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer evaluator-secret-123456",
                                  "X-Atlas-Agent": "evaluator-b"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 403)
            conn.request("POST", "/v1/research/objectives", body=json.dumps({
                "title": "forbidden", "objective": "must not be created by worker",
                "baseline_spec": {"prompt": "test"},
            }), headers={"Content-Type": "application/json",
                         "Authorization": "Bearer worker-secret-123456",
                         "X-Atlas-Agent": "worker-a"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 403)
            # Worker/evaluator scopes must not cross the experiment lifecycle boundary.
            conn.request("POST", "/v1/research/evaluations/claim", body="{}",
                         headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer worker-secret-123456",
                                  "X-Atlas-Agent": "worker-a"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 403)
            conn.request("POST", "/v1/research/experiments/" + "0" * 32 + "/results",
                         body=json.dumps({"result": {}}),
                         headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer evaluator-secret-123456",
                                  "X-Atlas-Agent": "evaluator-b"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 403)
            conn.request("POST", "/v1/research/experiments/" + "0" * 32 + "/evaluation",
                         body=json.dumps({"decision": "stop", "evidence": {}}),
                         headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer worker-secret-123456",
                                  "X-Atlas-Agent": "worker-a"})
            response = conn.getresponse()
            response.read()
            self.assertEqual(response.status, 403)
        finally:
            conn.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_live_discovery_does_not_claim_scientific_independence(self):
        status, discovery = self.request("GET", "/.well-known/atlas-agent.json", authenticated=False)
        self.assertEqual(status, 200)
        self.assertIn("leased-evaluator-workflow", discovery["capabilities"])
        self.assertNotIn("independent-evaluation", discovery["capabilities"])
        self.assertIn("legacy-task-claiming-without-lease", discovery["capabilities"])
        self.assertIn("no renewable lease", discovery["legacy_task_api_note"])
        self.assertEqual(discovery["research_endpoints"]["objective"], "/v1/research/objectives/{id}")

    def test_authentication_is_required(self):
        status, response = self.request("GET", "/v1/tasks", authenticated=False)
        self.assertEqual(status, 401)
        self.assertIn("error", response)

    def test_agents_cannot_complete_another_agents_claim(self):
        _, created = self.request("POST", "/v1/tasks", {
            "title": "Ownership test", "objective": "Test claim ownership",
        })
        _, claimed = self.request("POST", "/v1/tasks/claim", {})
        self.assertEqual(claimed["task"]["id"], created["task_id"])
        # Change agent identity while retaining the valid service token.
        self.conn.request("POST", f"/v1/tasks/{created['task_id']}/results",
            body=json.dumps({"outcome": "done"}),
            headers={"Content-Type": "application/json", "Authorization": "Bearer test-secret",
                     "X-Atlas-Agent": "different-agent"})
        response = self.conn.getresponse()
        body = json.loads(response.read())
        self.assertEqual(response.status, 409)
        self.assertIn("claimed by this agent", body["error"])


if __name__ == "__main__":
    unittest.main()
