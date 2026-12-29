import tempfile
import unittest

from atlas_research_core.research_controller import ResearchController


class ResearchControllerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.controller = ResearchController(self.temp.name + "/research.sqlite")
        created = self.controller.create_objective(
            "Improve task accuracy", "Measure a defined benchmark outcome.",
            {"dataset": "public-v1", "variant": "baseline"},
            max_iterations=3, max_experiments=4,
        )
        self.objective_id = created["objective_id"]
        self.baseline_id = created["initial_experiment_id"]

    def tearDown(self):
        self.temp.cleanup()

    def test_evaluation_automatically_queues_next_iteration(self):
        job = self.controller.claim("worker-a", lease_seconds=60)
        self.assertEqual(job["id"], self.baseline_id)
        self.controller.submit_result(job["id"], "worker-a", {"score": 0.4})
        self.controller.claim_pending_evaluation("independent-evaluator")
        decision = self.controller.evaluate(
            job["id"], "independent-evaluator", "iterate",
            {"baseline_score": 0.4, "failure_pattern": "multi_step"},
            {"dataset": "public-v1", "variant": "intervention-1"},
        )
        self.assertTrue(decision["next_experiment_id"])
        next_job = self.controller.claim("worker-b")
        self.assertEqual(next_job["id"], decision["next_experiment_id"])
        self.assertEqual(next_job["parent_id"], self.baseline_id)
        self.assertEqual(next_job["iteration"], 1)

    def test_objective_creation_configures_budget_and_exposes_status(self):
        controller = ResearchController(self.temp.name + "/created-budget.sqlite")
        created = controller.create_objective(
            "bounded objective", "stay within declared spend",
            {"prompt": "bounded"},
            max_cost_usd="2.00", max_request_cost_usd="0.50",
        )
        job = controller.claim("worker-a")
        self.assertEqual(job["spend_reservation"]["reserved_cost_usd"], "0.500000")
        state = controller.get_objective(created["objective_id"])
        self.assertEqual(state["spend_budget"]["max_cost_usd"], "2.000000")
        self.assertEqual(state["spend_budget"]["reserved_cost_usd"], "0.500000")

    def test_objective_budget_requires_both_total_and_request_limits(self):
        with self.assertRaisesRegex(ValueError, "configured together"):
            self.controller.create_objective(
                "invalid budget", "missing request limit", {"prompt": "x"},
                max_cost_usd="1.00",
            )

    def test_budgeted_claim_reserves_before_granting_lease(self):
        from atlas_research_core.spend_budget import SpendBudget
        budget = SpendBudget(self.temp.name + "/research.sqlite")
        budget.set_budget(self.objective_id, "1.00")
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET spec_json=? WHERE id=?",
                       ('{"prompt":"bounded"}', self.baseline_id))
            db.execute("UPDATE objectives SET max_request_cost_microusd=400000 WHERE id=?",
                       (self.objective_id,))
            db.commit()
        job = self.controller.claim("worker-budgeted")
        self.assertEqual(job["spend_reservation"]["reserved_cost_usd"], "0.400000")
        state = budget.status(self.objective_id)
        self.assertEqual(state["reserved_cost_usd"], "0.400000")
        self.assertEqual(state["remaining_cost_usd"], "0.600000")

    def test_budgeted_claim_fails_closed_without_request_reservation(self):
        from atlas_research_core.spend_budget import SpendBudget
        budget = SpendBudget(self.temp.name + "/research.sqlite")
        budget.set_budget(self.objective_id, "1.00")
        with self.assertRaisesRegex(ValueError, "per-request reservation ceiling"):
            self.controller.claim("worker-budgeted")
        state = self.controller.get_objective(self.objective_id)
        self.assertEqual(state["experiments"][0]["status"], "queued")
        self.assertEqual(budget.status(self.objective_id)["reserved_cost_usd"], "0.000000")

    def test_dispatch_marker_requires_active_worker_lease(self):
        from atlas_research_core.spend_budget import SpendBudget
        budget = SpendBudget(self.temp.name + "/research.sqlite")
        budget.set_budget(self.objective_id, "1.00")
        with self.controller._connect() as db:
            db.execute("UPDATE objectives SET max_request_cost_microusd=400000 WHERE id=?",
                       (self.objective_id,))
            db.commit()
        job = self.controller.claim("worker-a")
        marked = self.controller.mark_dispatched(job["id"], "worker-a")
        self.assertEqual(marked["status"], "unknown")
        with self.assertRaises(PermissionError):
            self.controller.mark_dispatched(job["id"], "worker-b")
        self.assertEqual(budget.status(self.objective_id)["reserved_cost_usd"], "0.400000")

    def test_claim_persists_provider_attempt_and_dispatch_fingerprint(self):
        import hashlib
        job = self.controller.claim("worker-correlation")
        attempt = job["provider_attempt"]
        self.assertEqual(len(attempt["attempt_id"]), 32)
        self.assertEqual(attempt["status"], "claimed")
        fingerprint = hashlib.sha256(b"canonical request").hexdigest()
        dispatched = self.controller.mark_dispatched(
            job["id"], "worker-correlation", attempt_id=attempt["attempt_id"],
            provider="openrouter", request_fingerprint=fingerprint,
        )
        persisted = self.controller.get_provider_attempt(job["id"])
        self.assertEqual(persisted["attempt_id"], attempt["attempt_id"])
        self.assertEqual(persisted["status"], "dispatched")
        self.assertEqual(persisted["provider"], "openrouter")
        self.assertEqual(persisted["request_fingerprint"], fingerprint)

    def test_dispatched_unbudgeted_attempt_is_not_retried_after_worker_lease_expires(self):
        job = self.controller.claim("worker-a", lease_seconds=10)
        attempt = job["provider_attempt"]
        self.controller.mark_dispatched(
            job["id"], "worker-a", attempt_id=attempt["attempt_id"],
            provider="test-provider",
            request_fingerprint="b" * 64,
        )
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (job["id"],))
            db.commit()
        self.assertIsNone(self.controller.claim("worker-b"))
        state = self.controller.get_objective(self.objective_id)
        self.assertEqual(state["experiments"][0]["status"], "failed")
        persisted = self.controller.get_provider_attempt(job["id"])
        self.assertEqual(persisted["status"], "unknown")

    def test_unknown_spend_resolution_requires_inactive_experiment(self):
        controller = ResearchController(self.temp.name + "/resolve-budget.sqlite")
        created = controller.create_objective(
            "resolve budget", "test safe recovery", {"prompt": "bounded"},
            max_cost_usd="1.00", max_request_cost_usd="0.40",
        )
        job = controller.claim("worker-resolve")
        controller.mark_dispatched(job["id"], "worker-resolve")
        evidence = {
            "kind": "transport_failure_before_request_write",
            "reference": "trace-closed-001",
            "detail": "Transport instrumentation confirms no request bytes were written.",
        }
        with self.assertRaisesRegex(PermissionError, "must be terminal"):
            controller.resolve_unknown_spend(job["id"], evidence=evidence, resolved_by="coordinator")
        with controller._connect() as db:
            db.execute(
                "UPDATE experiments SET status='failed',worker_id=NULL,lease_until=NULL WHERE id=?",
                (job["id"],),
            )
            db.commit()
        resolved = controller.resolve_unknown_spend(
            job["id"], evidence=evidence, resolved_by="coordinator",
        )
        self.assertEqual(resolved["status"], "released")
        with controller._session() as db:
            events = db.execute(
                "SELECT event_type,payload_json FROM events WHERE experiment_id=? ORDER BY id",
                (job["id"],),
            ).fetchall()
        self.assertIn("spend_reservation_released_with_evidence", [row["event_type"] for row in events])

    def test_dispatched_budgeted_lease_cannot_be_reclaimed_blindly(self):
        from atlas_research_core.spend_budget import SpendBudget
        budget = SpendBudget(self.temp.name + "/research.sqlite")
        budget.set_budget(self.objective_id, "1.00")
        with self.controller._connect() as db:
            db.execute("UPDATE objectives SET max_request_cost_microusd=400000 WHERE id=?",
                       (self.objective_id,))
            db.commit()
        first = self.controller.claim("worker-a", lease_seconds=10)
        budget.mark_unknown(first["id"], request_id="possibly-submitted")
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (first["id"],))
            db.commit()
        self.assertIsNone(self.controller.claim("worker-b", lease_seconds=10))
        self.assertEqual(budget.reservation(first["id"])["status"], "unknown")
        self.assertEqual(budget.status(self.objective_id)["reserved_cost_usd"], "0.400000")

    def test_expired_budgeted_lease_is_held_unknown_not_retried(self):
        from atlas_research_core.spend_budget import SpendBudget
        budget = SpendBudget(self.temp.name + "/research.sqlite")
        budget.set_budget(self.objective_id, "1.00")
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET spec_json=? WHERE id=?",
                       ('{"prompt":"bounded"}', self.baseline_id))
            db.execute("UPDATE objectives SET max_request_cost_microusd=400000 WHERE id=?",
                       (self.objective_id,))
            db.commit()
        first = self.controller.claim("worker-a", lease_seconds=10)
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (first["id"],))
            db.commit()
        self.assertIsNone(self.controller.claim("worker-b", lease_seconds=10))
        self.assertEqual(self.controller.get_objective(self.objective_id)["experiments"][0]["status"], "failed")
        self.assertEqual(budget.reservation(first["id"])["status"], "unknown")
        self.assertEqual(budget.status(self.objective_id)["reserved_cost_usd"], "0.400000")

    def test_expired_lease_is_recoverable(self):
        job = self.controller.claim("worker-a", lease_seconds=10)
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (job["id"],))
            db.commit()
        reclaimed = self.controller.claim("worker-b")
        self.assertEqual(reclaimed["id"], job["id"])
        self.assertEqual(reclaimed["worker_id"], "worker-b")
        self.assertEqual(reclaimed["attempts"], 2)

    def test_worker_cannot_submit_after_lease_or_as_another_worker(self):
        job = self.controller.claim("worker-a")
        with self.assertRaises(PermissionError):
            self.controller.submit_result(job["id"], "worker-b", {"score": 1})
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET lease_until=0 WHERE id=?", (job["id"],))
            db.commit()
        with self.assertRaises(PermissionError):
            self.controller.submit_result(job["id"], "worker-a", {"score": 1})

    def test_acceptance_stops_objective(self):
        job = self.controller.claim("worker-a")
        self.controller.submit_result(job["id"], "worker-a", {"score": 0.9})
        self.controller.claim_pending_evaluation("evaluator")
        result = self.controller.evaluate(job["id"], "evaluator", "accept",
                                           {"held_out_score": 0.9})
        self.assertEqual(result["objective_status"], "completed")
        self.assertIsNone(self.controller.claim("worker-b"))

    def test_lease_duration_must_be_a_bounded_integer(self):
        with self.assertRaises(ValueError):
            self.controller.claim("worker-a", lease_seconds=True)
        job = self.controller.claim("worker-a", lease_seconds=30)
        with self.assertRaises(ValueError):
            self.controller.heartbeat(job["id"], "worker-a", lease_seconds=0)

    def test_iteration_limit_stops_automatic_queueing(self):
        limited = ResearchController(self.temp.name + "/limited.sqlite")
        created = limited.create_objective(
            "Bounded", "Stop at one iteration.", {"kind": "baseline"},
            max_iterations=1, max_experiments=3,
        )
        job = limited.claim("worker-a")
        limited.submit_result(job["id"], "worker-a", {"score": 0.2})
        limited.claim_pending_evaluation("evaluator")
        result = limited.evaluate(job["id"], "evaluator", "iterate",
                                  {"score": 0.2}, {"kind": "revision"})
        self.assertEqual(result["objective_status"], "limit_reached")
        self.assertIsNone(limited.claim("worker-b"))


    def test_evaluation_claim_is_exclusive_and_expired_claim_is_recoverable(self):
        job = self.controller.claim("worker-a")
        self.controller.submit_result(job["id"], "worker-a", {"score": 0.5})
        first = self.controller.claim_pending_evaluation("evaluator-a", lease_seconds=30)
        self.assertEqual(first["id"], job["id"])
        self.assertIsNone(self.controller.claim_pending_evaluation("evaluator-b"))
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET evaluation_lease_until=0 WHERE id=?", (job["id"],))
            db.commit()
        second = self.controller.claim_pending_evaluation("evaluator-b", lease_seconds=30)
        self.assertEqual(second["id"], job["id"])
        with self.assertRaises(PermissionError):
            self.controller.evaluate(job["id"], "evaluator-a", "accept", {})
        self.assertGreater(self.controller.heartbeat_evaluation(job["id"], "evaluator-b"), 0)

    def test_evaluator_cannot_submit_after_lease_expiry(self):
        job = self.controller.claim("worker-a")
        self.controller.submit_result(job["id"], "worker-a", {"score": 0.5})
        self.controller.claim_pending_evaluation("evaluator-a", lease_seconds=30)
        with self.controller._connect() as db:
            db.execute("UPDATE experiments SET evaluation_lease_until=0 WHERE id=?", (job["id"],))
            db.commit()
        with self.assertRaises(PermissionError):
            self.controller.evaluate(job["id"], "evaluator-a", "accept", {})

if __name__ == "__main__":
    unittest.main()
