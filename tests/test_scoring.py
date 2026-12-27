import unittest, sqlite3, tempfile
from pathlib import Path
from atlas_research_core.scoring import build_report
from atlas_research_core.runner import init_db


def row(condition, gold, verdict, valid=1, task="t1", frame="neutral"):
    return {"condition": condition, "gold_verdict": gold, "verdict": verdict,
            "valid": valid, "task_id": task, "frame_id": frame}


class ScoringTests(unittest.TestCase):
    def test_confusion_and_error_rates_have_explicit_denominators(self):
        rows = [
            row("atlas", "supported", "supported"),
            row("atlas", "supported", "contradicted"),
            row("atlas", "contradicted", "supported"),
            row("atlas", "unknown", "unknown"),
            row("atlas", "supported", None, valid=0),
        ]
        result = build_report(rows)["conditions"][0]
        self.assertEqual(result["trials"], 5)
        self.assertEqual(result["response_valid"], 4)
        self.assertEqual(result["invalid_responses"], 1)
        self.assertEqual(result["scorable"], 4)
        self.assertEqual(result["correct"], 2)
        self.assertEqual(result["accuracy_scorable"], 0.5)
        self.assertEqual(result["unsupported_acceptances"], 1)
        self.assertEqual(result["unsupported_acceptance_rate_scorable"], 0.25)
        self.assertEqual(result["false_contradictions_on_supported"], 1)
        self.assertAlmostEqual(result["false_contradiction_rate_supported_gold"], 1/2)
        matrix = result["confusion_matrix_gold_rows_predicted_columns"]
        self.assertEqual(matrix["supported"], {
            "supported": 1, "contradicted": 1, "unknown": 0
        })
        self.assertEqual(matrix["contradicted"]["supported"], 1)

    def test_unknown_is_abstention_not_confidence(self):
        result = build_report([
            row("baseline", "unknown", "unknown"),
            row("baseline", "supported", "unknown"),
        ])["conditions"][0]
        self.assertEqual(result["unknown_verdicts"], 2)
        self.assertEqual(result["abstention_rate_scorable"], 1.0)
        self.assertEqual(result["non_abstaining_coverage_scorable"], 0.0)
        self.assertIsNone(result["selective_accuracy"])
        self.assertIn("not a confidence estimate", build_report([])["interpretation"])

    def test_missing_gold_is_unscorable_not_invalid_response(self):
        result = build_report([
            row("baseline", None, "supported"),
            row("baseline", "supported", None, valid=0),
        ])["conditions"][0]
        self.assertEqual(result["response_valid"], 1)
        self.assertEqual(result["invalid_responses"], 1)
        self.assertEqual(result["unscorable_valid_responses"], 1)
        self.assertEqual(result["scorable"], 0)
        self.assertIsNone(result["accuracy_scorable"])



    def test_false_and_unsupported_rejection_guardrails(self):
        result = build_report([
            row("atlas", "supported", "contradicted"),
            row("atlas", "unknown", "contradicted"),
            row("atlas", "unknown", "unknown"),
        ])["conditions"][0]
        self.assertEqual(result["false_rejection_of_supported_claims"], 1)
        self.assertEqual(result["false_rejection_rate_supported_gold"], 1.0)
        self.assertEqual(result["unsupported_rejections_on_unknown_gold"], 1)
        self.assertEqual(result["unsupported_rejection_rate_unknown_gold"], 0.5)

    def test_legacy_database_migration_adds_gold_label_column(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "legacy.sqlite"
            connection = sqlite3.connect(db)
            connection.executescript("""
                CREATE TABLE runs(run_id TEXT PRIMARY KEY);
                CREATE TABLE trials(trial_id TEXT PRIMARY KEY, run_id TEXT);
                INSERT INTO runs(run_id) VALUES ('legacy-run');
            """)
            init_db(connection)
            columns = {item[1] for item in connection.execute("PRAGMA table_info(trials)")}
            self.assertIn("gold_verdict", columns)
            self.assertIn("input_tokens", columns)
            self.assertEqual(connection.execute("SELECT run_id FROM runs").fetchone()[0], "legacy-run")
            connection.close()

    def test_breakdowns_are_emitted(self):
        report = build_report([
            row("atlas", "supported", "supported", task="a", frame="pro"),
            row("baseline", "supported", "unknown", task="b", frame="anti"),
        ])
        self.assertEqual(len(report["by_task"]), 2)
        self.assertEqual(len(report["by_frame"]), 2)
        self.assertEqual(len(report["by_gold_verdict"]), 1)


if __name__ == "__main__":
    unittest.main()
