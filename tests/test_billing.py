import unittest

from atlas_research_core.billing import validate_cost_evidence


class BillingEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.attempt = {"attempt_id": "a" * 32, "provider": "provider-x"}

    def evidence(self, **overrides):
        value = {
            "provider": "provider-x",
            "authoritative": True,
            "cost_usd": "0.125000",
            "cost_source": "provider.billing.lookup",
            "provider_reference": "generation-123",
            "request_id": "request-123",
            "attempt_id": self.attempt["attempt_id"],
        }
        value.update(overrides)
        return value

    def test_valid_authoritative_evidence_is_normalized(self):
        result = validate_cost_evidence(
            self.evidence(), provider="provider-x", attempt=self.attempt,
            expected_request_id="request-123",
        )
        self.assertEqual(result["cost_usd"], "0.125000")
        self.assertTrue(result["authoritative"])

    def test_rejects_provider_mismatch(self):
        with self.assertRaisesRegex(ValueError, "provider"):
            validate_cost_evidence(self.evidence(), provider="other", attempt=self.attempt)

    def test_rejects_non_authoritative_cost(self):
        with self.assertRaisesRegex(ValueError, "not authoritative"):
            validate_cost_evidence(self.evidence(authoritative=False),
                                   provider="provider-x", attempt=self.attempt)

    def test_rejects_mismatched_attempt_or_request(self):
        with self.assertRaisesRegex(ValueError, "Atlas attempt"):
            validate_cost_evidence(self.evidence(attempt_id="b" * 32),
                                   provider="provider-x", attempt=self.attempt)
        with self.assertRaisesRegex(ValueError, "request ID"):
            validate_cost_evidence(self.evidence(), provider="provider-x",
                                   attempt=self.attempt, expected_request_id="other")

    def test_operator_reference_requires_attempt_binding(self):
        with self.assertRaisesRegex(ValueError, "not bound"):
            validate_cost_evidence(
                self.evidence(attempt_id=None), provider="provider-x",
                attempt=self.attempt, operator_reference="generation-123",
            )
        result = validate_cost_evidence(
            self.evidence(), provider="provider-x", attempt=self.attempt,
            operator_reference="generation-123",
        )
        self.assertEqual(result["provider_reference"], "generation-123")

    def test_rejects_invalid_cost_values(self):
        for cost in (None, True, "NaN", "Infinity", "-0.01", "not-a-number"):
            with self.subTest(cost=cost):
                with self.assertRaises(ValueError):
                    validate_cost_evidence(
                        self.evidence(cost_usd=cost),
                        provider="provider-x", attempt=self.attempt,
                    )


if __name__ == "__main__":
    unittest.main()
