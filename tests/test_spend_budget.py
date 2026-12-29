import tempfile
import threading
import unittest

from atlas_research_core.spend_budget import SpendBudget


class SpendBudgetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = self.temp.name + "/atlas.sqlite"
        self.ledger = SpendBudget(self.path)
        self.ledger.set_budget("objective-a", "1.000000")

    def tearDown(self):
        self.temp.cleanup()

    def test_reservation_prevents_overspend_and_is_idempotent(self):
        first = self.ledger.reserve("objective-a", "experiment-a", "0.600000", provider="openrouter")
        repeated = self.ledger.reserve("objective-a", "experiment-a", "0.600000", provider="openrouter")
        self.assertEqual(first["experiment_id"], repeated["experiment_id"])
        with self.assertRaises(ValueError):
            self.ledger.reserve("objective-a", "experiment-b", "0.500001")
        self.assertEqual(self.ledger.status("objective-a")["remaining_cost_usd"], "0.400000")

    def test_finalized_reservation_cannot_authorize_another_attempt(self):
        self.ledger.reserve("objective-a", "experiment-a", "0.25")
        self.ledger.settle("experiment-a", "0.10", cost_source="provider", authoritative=True)
        with self.assertRaisesRegex(ValueError, "finalized reservation"):
            self.ledger.reserve("objective-a", "experiment-a", "0.25")
        self.ledger.reserve("objective-a", "experiment-b", "0.25")
        self.ledger.release("experiment-b", confirmed_not_submitted=True)
        with self.assertRaisesRegex(ValueError, "finalized reservation"):
            self.ledger.reserve("objective-a", "experiment-b", "0.25")

    def test_zero_request_reservation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            self.ledger.reserve("objective-a", "experiment-zero", "0")

    def test_settlement_requires_authoritative_cost_and_is_idempotent(self):
        self.ledger.reserve("objective-a", "experiment-a", "0.600000")
        with self.assertRaises(ValueError):
            self.ledger.settle("experiment-a", "0.12", cost_source="provider", authoritative=False)
        settled = self.ledger.settle(
            "experiment-a", "0.120001", cost_source="openrouter.usage.cost",
            authoritative=True, request_id="gen-123",
        )
        self.assertEqual(settled["actual_cost_usd"], "0.120001")
        self.assertEqual(self.ledger.status("objective-a")["remaining_cost_usd"], "0.879999")
        self.ledger.settle("experiment-a", "0.120001", cost_source="repeat", authoritative=True)

    def test_unknown_cost_keeps_reservation_held_until_reconciliation(self):
        self.ledger.reserve("objective-a", "experiment-a", "0.400000")
        self.ledger.mark_unknown("experiment-a", request_id="req-1")
        self.assertEqual(self.ledger.status("objective-a")["reserved_cost_usd"], "0.400000")
        with self.assertRaises(ValueError):
            self.ledger.release("experiment-a", confirmed_not_submitted=True)
        self.ledger.settle("experiment-a", "0.31", cost_source="billing reconciliation",
                           authoritative=True)
        self.assertEqual(self.ledger.status("objective-a")["reserved_cost_usd"], "0.000000")

    def test_release_requires_positive_non_submission_confirmation(self):
        self.ledger.reserve("objective-a", "experiment-a", "0.25")
        with self.assertRaises(ValueError):
            self.ledger.release("experiment-a", confirmed_not_submitted=False)
        self.ledger.release("experiment-a", confirmed_not_submitted=True)
        self.assertEqual(self.ledger.status("objective-a")["remaining_cost_usd"], "1.000000")

    def test_budget_cannot_be_reduced_below_committed_spend(self):
        self.ledger.reserve("objective-a", "experiment-a", "0.7")
        with self.assertRaises(ValueError):
            self.ledger.set_budget("objective-a", "0.6")

    def test_concurrent_reservations_cannot_exceed_budget(self):
        barrier = threading.Barrier(2)
        outcomes = []
        def reserve(experiment_id):
            barrier.wait()
            try:
                self.ledger.reserve("objective-a", experiment_id, "0.7")
                outcomes.append("reserved")
            except ValueError:
                outcomes.append("rejected")
        threads = [threading.Thread(target=reserve, args=(name,))
                   for name in ("experiment-a", "experiment-b")]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertCountEqual(outcomes, ["reserved", "rejected"])
        self.assertEqual(self.ledger.status("objective-a")["reserved_cost_usd"], "0.700000")

    def test_amounts_reject_precision_loss_and_non_finite_values(self):
        for value in ("NaN", "Infinity", "-0.01", "0.0000001", True):
            with self.assertRaises(ValueError):
                self.ledger.set_budget("bad-" + str(value), value)


if __name__ == "__main__":
    unittest.main()
