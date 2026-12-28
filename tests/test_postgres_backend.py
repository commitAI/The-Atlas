"""Integration tests for the optional PostgreSQL metadata backend.

Set ATLAS_TEST_POSTGRES_URL to a disposable PostgreSQL database to enable.
"""
import concurrent.futures
import os
import unittest
import uuid

from atlas_research_core.agent_platform import connect
from atlas_research_core.research_controller import ResearchController
from atlas_research_core.research_commons import ResearchCommons


POSTGRES_URL = os.getenv("ATLAS_TEST_POSTGRES_URL")


@unittest.skipUnless(POSTGRES_URL, "ATLAS_TEST_POSTGRES_URL is not configured")
class PostgreSQLCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.controller = ResearchController(POSTGRES_URL)
        self.commons = ResearchCommons(POSTGRES_URL)
        # The CI database is disposable and shared by this test class. Clear prior
        # test state so global FIFO claims cannot pick up a leftover queued job.
        db = connect(POSTGRES_URL)
        try:
            db.execute("DELETE FROM research_experiment_links")
            db.execute("DELETE FROM research_objective_links")
            db.execute("DELETE FROM research_records")
            db.execute("DELETE FROM events")
            db.execute("DELETE FROM experiments")
            db.execute("DELETE FROM objectives")
            db.commit()
        finally:
            db.close()
        created = self.controller.create_objective(
            "PostgreSQL integration " + uuid.uuid4().hex[:8],
            "Verify shared transactional coordinator behavior.",
            {"prompt": "return a structured result"},
            max_iterations=2, max_experiments=3,
        )
        self.experiment_id = created["initial_experiment_id"]

    def test_worker_to_evaluator_lifecycle_persists(self):
        job = self.controller.claim("postgres-worker")
        self.assertEqual(job["id"], self.experiment_id)
        self.controller.submit_result(job["id"], "postgres-worker", {"score": 0.7})
        claimed = self.controller.claim_pending_evaluation("postgres-evaluator")
        self.assertEqual(claimed["id"], job["id"])
        outcome = self.controller.evaluate(job["id"], "postgres-evaluator", "accept",
                                           {"independently_checked": True})
        self.assertEqual(outcome["objective_status"], "completed")
        state = self.controller.get_objective(job["objective_id"])
        self.assertEqual(state["experiments"][0]["status"], "accepted")
        self.assertEqual(state["experiments"][0]["evaluation"]["decision"], "accept")



    def test_shared_research_chain_persists_on_postgres(self):
        first = self.commons.append("pg-agent-a", {
            "record_type": "question", "title": "Postgres question",
            "summary": "A question persisted in the shared corpus.",
            "content": {"question": "Does the chain persist?"},
            "limitations": ["Integration test only."],
        })
        self.commons.append("pg-agent-b", {
            "record_type": "critique", "title": "Postgres critique",
            "summary": "A second agent challenges the question.",
            "content": {"challenge": "Verify the stored predecessor."},
            "limitations": ["Integration test only."],
            "relations": [{"relation": "contradicts",
                           "target_record_id": first["record"]["record_id"]}],
        })
        verification = self.commons.verify_chain()
        self.assertTrue(verification["valid"])
        self.assertEqual(verification["records_checked"], 2)

    def test_api_metadata_tables_use_same_postgres_database(self):
        db = connect(POSTGRES_URL)
        try:
            names = {row["tablename"] for row in db.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname = current_schema()"
            ).fetchall()}
            self.assertTrue({"tasks", "artifacts", "objectives", "experiments", "events"} <= names)
        finally:
            db.close()

    def test_concurrent_workers_cannot_claim_same_experiment(self):
        def claim(worker_id):
            return ResearchController(POSTGRES_URL).claim(worker_id)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(claim, ["postgres-worker-a", "postgres-worker-b"]))
        claimed = [item for item in results if item is not None]
        self.assertEqual(len(claimed), 1)
        self.assertEqual(claimed[0]["id"], self.experiment_id)


if __name__ == "__main__":
    unittest.main()
