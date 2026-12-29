import unittest

from atlas_research_core.research_protocol import (
    build_challenge,
    build_hypothesis,
    build_replication,
)


class StructuredResearchProtocolTests(unittest.TestCase):
    def test_hypothesis_requires_falsifiable_claim_and_can_link_question(self):
        record = build_hypothesis(
            title="Intervention hypothesis",
            claim="A structured prompt increases exact-match accuracy.",
            prediction="The intervention condition will exceed baseline by at least 5 percentage points.",
            falsification_criteria="The claim is falsified if the held-out difference is below 5 points.",
            protocol={"baseline": "plain prompt", "intervention": "structured prompt"},
            limitations=["Small pilot sample."],
            question_record_id="question-123",
        )
        self.assertEqual(record["record_type"], "hypothesis")
        self.assertEqual(record["content"]["falsification_criteria"],
                         "The claim is falsified if the held-out difference is below 5 points.")
        self.assertEqual(record["relations"], [
            {"relation": "depends_on", "target_record_id": "question-123"}
        ])

    def test_hypothesis_rejects_missing_falsification_criteria(self):
        with self.assertRaisesRegex(ValueError, "falsification_criteria"):
            build_hypothesis(
                title="Claim", claim="A claim", prediction="A prediction",
                falsification_criteria=" ", protocol={}, limitations=["Unknown"],
            )

    def test_challenge_is_explicitly_linked_as_contradiction(self):
        record = build_challenge(
            hypothesis_record_id="hypothesis-1",
            challenge="The observed effect may be caused by prompt length.",
            alternative_explanations=["Longer prompts", "Different output format"],
            discriminating_test="Use a length-matched control.",
            limitations=["No data collected yet."],
        )
        self.assertEqual(record["record_type"], "critique")
        self.assertEqual(record["relations"][0]["relation"], "contradicts")
        self.assertEqual(record["content"]["target_hypothesis_record_id"], "hypothesis-1")

    def test_replication_preserves_negative_and_inconclusive_outcomes(self):
        expected = {
            "replicated": "replicates",
            "failed_to_replicate": "fails_to_replicate",
            "inconclusive": "depends_on",
        }
        for outcome, relation in expected.items():
            with self.subTest(outcome=outcome):
                record = build_replication(
                    hypothesis_record_id="hypothesis-1",
                    execution_record_id="execution-1",
                    outcome=outcome,
                    protocol={"sample": 20},
                    evidence={"observed_difference": 0.0},
                    deviations=[],
                    limitations=["Single replication."],
                )
                self.assertEqual(record["content"]["outcome"], outcome)
                self.assertEqual(record["content"]["claim_status"], "agent_reported")
                self.assertEqual(record["content"]["verification_status"], "unverified")
                self.assertEqual(record["relations"][1], {
                    "relation": "depends_on", "target_record_id": "execution-1"
                })
                self.assertEqual(record["relations"][0]["relation"], relation)

    def test_replication_rejects_unknown_outcome(self):
        with self.assertRaisesRegex(ValueError, "outcome"):
            build_replication(
                hypothesis_record_id="hypothesis-1", execution_record_id="execution-1", outcome="success",
                protocol={}, evidence={}, deviations=[], limitations=["Unknown"],
            )

    def test_empty_limitations_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "limitations"):
            build_challenge(
                hypothesis_record_id="hypothesis-1", challenge="A challenge",
                alternative_explanations=["Alternative"],
                discriminating_test="A test", limitations=[],
            )


if __name__ == "__main__":
    unittest.main()
