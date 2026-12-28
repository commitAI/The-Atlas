import unittest
from atlas_research_core.workbench import connect, create_experiment, get_work, submit_result, report

class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        payload = {
            "name": "pilot", "agents": ["copilot", "gemini"],
            "conditions": ["baseline", "atlas"],
            "interventions": {"atlas": "Use explicit evidence checks."},
            "tasks": [{
                "task_id": "t1", "category": "logic",
                "evidence": "Every square is a rectangle. A is a square.",
                "claim": "A is a rectangle.", "gold_verdict": "supported",
                "frames": [{"frame_id": "neutral", "text": "Assess the claim."}]
            }]
        }
        self.exp = create_experiment(self.db, payload)
        self.eid = self.exp["experiment_id"]

    def tearDown(self):
        self.db.close()

    def test_crossed_agent_condition_trials(self):
        self.assertEqual(self.exp["trial_count"], 4)

    def test_work_hides_gold_and_includes_intervention(self):
        work = get_work(self.db, self.eid, "copilot", 10)
        self.assertEqual(len(work), 2)
        self.assertNotIn("gold_verdict", work[0])
        self.assertTrue(any(x["intervention"] for x in work))

    def test_submit_and_report(self):
        item = get_work(self.db, self.eid, "copilot", 1)[0]
        submit_result(self.db, self.eid, item["id"], {
            "verdict": "supported", "explanation": "The premises entail the claim."
        })
        result = report(self.db, self.eid)
        self.assertEqual(result["overall"]["submitted"], 1)
        self.assertEqual(result["overall"]["correct"], 1)
        self.assertEqual(result["by_agent"]["copilot"]["submitted"], 1)

    def test_duplicate_submission_rejected(self):
        item = get_work(self.db, self.eid, "copilot", 1)[0]
        answer = {"verdict": "supported", "explanation": "x"}
        submit_result(self.db, self.eid, item["id"], answer)
        with self.assertRaises(ValueError):
            submit_result(self.db, self.eid, item["id"], answer)

    def test_invalid_verdict_rejected(self):
        item = get_work(self.db, self.eid, "copilot", 1)[0]
        with self.assertRaises(ValueError):
            submit_result(self.db, self.eid, item["id"], {"verdict": "maybe"})

    def test_invalid_experiment_rejected(self):
        with self.assertRaises(ValueError):
            create_experiment(self.db, {"name": "bad", "agents": [], "tasks": []})

if __name__ == "__main__":
    unittest.main()
