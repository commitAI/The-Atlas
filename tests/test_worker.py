import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from atlas_research_core.artifact_store import FileArtifactStore
from atlas_research_core.research_controller import ResearchController
from atlas_research_core.research_commons import ResearchCommons
from atlas_research_core.worker import run_once
from atlas_research_core.lease import LeaseLostError


class FakeProvider:
    name = "test-provider"

    def generate(self, prompt, settings=None):
        return {"text": "answer", "prompt_seen": prompt}


class WorkerTests(unittest.TestCase):
    def test_worker_executes_and_preserves_request_and_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            artifacts = FileArtifactStore(root / "artifacts")
            objective = controller.create_objective(
                "test", "exercise worker", {"prompt": "Return a test response"},
            )
            result = run_once(controller, FakeProvider(), artifacts, "worker-a")
            self.assertTrue(result["submitted"])
            state = controller.get_objective(objective["objective_id"])
            experiment = state["experiments"][0]
            self.assertEqual(experiment["status"], "awaiting_evaluation")
            self.assertEqual(experiment["result"]["execution_status"], "completed")
            self.assertEqual(len(experiment["result"]["artifact_refs"]), 2)
            request = json.loads(artifacts.get(experiment["result"]["artifact_refs"][0]))
            self.assertEqual(request["spec"]["prompt"], "Return a test response")
            response = json.loads(artifacts.get(experiment["result"]["artifact_refs"][1]))
            self.assertEqual(response["response"]["text"], "answer")
            commons = ResearchCommons(root / "research.sqlite")
            records = commons.list_for_objective(objective["objective_id"])
            executions = [item["record"] for item in records
                          if item["record"]["record_type"] == "execution"]
            self.assertEqual(len(executions), 1)
            self.assertEqual(executions[0]["record_id"], "execution-" + experiment["id"])
            self.assertEqual(executions[0]["provenance"]["contributor"], "worker-a")
            self.assertEqual(len(executions[0]["provenance"]["artifact_hashes"]), 2)
            self.assertEqual(controller.contribution_status(experiment["id"]), "published")

    def test_worker_preserves_reservation_and_provider_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "budgeted", "preserve spend provenance",
                {"prompt": "bounded request"},
                max_cost_usd="1.00", max_request_cost_usd="0.40",
            )

            class ProvenanceProvider:
                name = "openrouter"
                def generate(self, prompt, settings=None):
                    return {
                        "text": "answer", "provider": "openrouter",
                        "requested_model": "vendor/model",
                        "model": "vendor/model:route-a",
                        "request_id": "request-123",
                        "generation_id": "generation-123",
                        "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                        "request_policy": {"max_tokens": 64},
                    }
                def reconcile_cost(self, provenance, attempt, operator_reference=None):
                    return {
                        "provider": "openrouter", "authoritative": True,
                        "cost_usd": "0.0002",
                        "cost_source": "mock-provider-billing-api",
                        "provider_reference": "generation-123",
                        "request_id": provenance["request_id"],
                        "attempt_id": attempt["attempt_id"],
                    }

            result = run_once(controller, ProvenanceProvider(),
                              FileArtifactStore(root / "artifacts"), "worker-a")
            state = controller.get_objective(objective["objective_id"])
            experiment = state["experiments"][0]
            payload = experiment["result"]
            self.assertEqual(payload["spend_reservation"]["reserved_cost_usd"], "0.400000")
            self.assertEqual(payload["provider_provenance"]["generation_id"], "generation-123")
            self.assertEqual(payload["provider_provenance"]["usage"]["prompt_tokens"], 10)
            self.assertEqual(payload["billing_reconciliation"]["status"], "settled")
            self.assertEqual(payload["spend_reservation"]["status"], "settled")
            self.assertEqual(controller.spend_budget.status(objective["objective_id"])["settled_cost_usd"],
                             "0.000200")
            self.assertEqual(controller.spend_budget.status(objective["objective_id"])["reserved_cost_usd"],
                             "0.000000")


    def test_budgeted_generation_only_provider_keeps_reservation_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "generation only", "do not settle from usage estimates",
                {"prompt": "bounded request"},
                max_cost_usd="1.00", max_request_cost_usd="0.40",
            )
            class GenerationOnlyProvider:
                name = "generation-only"
                def generate(self, prompt, settings=None):
                    return {"text": "answer", "usage": {"total_tokens": 100}}
            run_once(controller, GenerationOnlyProvider(),
                     FileArtifactStore(root / "artifacts"), "worker-a")
            experiment = controller.get_objective(objective["objective_id"])["experiments"][0]
            reservation = controller.spend_budget.reservation(experiment["id"])
            self.assertEqual(reservation["status"], "unknown")
            self.assertEqual(reservation["reserved_cost_usd"], "0.400000")
            self.assertIsNone(reservation["actual_cost_usd"])

    def test_accepted_request_with_lost_response_keeps_full_reservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "response lost", "provider may have accepted the request",
                {"prompt": "bounded request"},
                max_cost_usd="1.00", max_request_cost_usd="0.40",
            )

            class LostResponseProvider:
                name = "openrouter"
                calls = 0
                def generate(self, prompt, settings=None):
                    self.calls += 1
                    raise TimeoutError("response stream disconnected after submission")

            provider = LostResponseProvider()
            result = run_once(controller, provider, FileArtifactStore(root / "artifacts"), "worker-a")
            experiment = controller.get_objective(objective["objective_id"])["experiments"][0]
            reservation = controller.spend_budget.reservation(experiment["id"])
            self.assertEqual(provider.calls, 1)
            self.assertEqual(result["execution_status"], "execution_error")
            self.assertEqual(reservation["status"], "unknown")
            self.assertEqual(controller.spend_budget.status(objective["objective_id"])["reserved_cost_usd"],
                             "0.400000")
            self.assertIsNone(reservation["actual_cost_usd"])

    def test_process_crash_after_dispatch_survives_coordinator_restart_without_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db_path = root / "research.sqlite"
            controller = ResearchController(db_path)
            objective = controller.create_objective(
                "worker crash", "do not retry a potentially submitted request",
                {"prompt": "bounded request"},
                max_cost_usd="1.00", max_request_cost_usd="0.40",
            )

            class CrashingProvider:
                name = "openrouter"
                calls = 0
                def generate(self, prompt, settings=None):
                    self.calls += 1
                    raise SystemExit("simulated worker process termination after dispatch")

            provider = CrashingProvider()
            with self.assertRaises(SystemExit):
                run_once(controller, provider, FileArtifactStore(root / "artifacts"), "worker-a")
            experiment = controller.get_objective(objective["objective_id"])["experiments"][0]
            self.assertEqual(provider.calls, 1)
            self.assertEqual(controller.spend_budget.reservation(experiment["id"])["status"], "unknown")

            restarted = ResearchController(db_path)
            with restarted._connect() as db:
                db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (experiment["id"],))
                db.commit()
            self.assertIsNone(restarted.claim("worker-b"))
            state = restarted.get_objective(objective["objective_id"])["experiments"][0]
            self.assertEqual(state["status"], "failed")
            self.assertEqual(restarted.spend_budget.reservation(experiment["id"])["status"], "unknown")
            self.assertEqual(restarted.spend_budget.status(objective["objective_id"])["reserved_cost_usd"],
                             "0.400000")
            self.assertEqual(provider.calls, 1)

    def test_local_worker_discards_result_after_heartbeat_failure(self):
        import time

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "Lease loss", "Do not submit after renewal fails", {"prompt": "wait"})
            calls = []

            def failed_heartbeat(experiment_id, worker_id, *, lease_seconds=300):
                calls.append(experiment_id)
                raise RuntimeError("coordinator unavailable")

            controller.heartbeat = failed_heartbeat

            class SlowProvider:
                name = "slow-local-provider"

                def generate(self, prompt, settings=None):
                    time.sleep(4)
                    return {"text": "late result"}

            with self.assertRaises(LeaseLostError):
                run_once(controller, SlowProvider(), FileArtifactStore(root / "artifacts"),
                         "worker-a", lease_seconds=10)

            state = controller.get_objective(objective["objective_id"])
            self.assertEqual(state["experiments"][0]["status"], "running")
            self.assertIsNone(state["experiments"][0]["result"])
            self.assertTrue(calls)

    def test_worker_records_provider_failure_as_result(self):
        class BrokenProvider:
            name = "broken"
            def generate(self, prompt, settings=None):
                raise RuntimeError("provider unavailable")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = ResearchController(root / "research.sqlite")
            objective = controller.create_objective(
                "test", "preserve failure", {"prompt": "run"},
            )
            result = run_once(controller, BrokenProvider(),
                              FileArtifactStore(root / "artifacts"), "worker-a")
            state = controller.get_objective(objective["objective_id"])
            self.assertEqual(result["execution_status"], "execution_error")
            self.assertEqual(state["experiments"][0]["result"]["error"]["message"],
                             "provider unavailable")
            commons = ResearchCommons(root / "research.sqlite")
            executions = [item["record"] for item in commons.list_for_objective(objective["objective_id"])
                          if item["record"]["record_type"] == "execution"]
            self.assertEqual(len(executions), 1)
            self.assertEqual(executions[0]["content"]["result"]["execution_status"], "execution_error")


if __name__ == "__main__":
    unittest.main()
