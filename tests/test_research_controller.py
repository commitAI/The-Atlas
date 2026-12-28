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
