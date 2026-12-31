import tempfile
import unittest

from atlas_research_core.research_commons import ResearchCommons


class ResearchCommonsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.commons = ResearchCommons(self.temp.name + "/atlas.sqlite")

    def tearDown(self):
        self.temp.cleanup()

    def contribution(self, **overrides):
        value = {
            "record_type": "question",
            "title": "Can an independent agent reproduce this result?",
            "summary": "A research question contributed to the shared Atlas corpus.",
            "content": {"question": "Can the reported effect be reproduced?"},
            "limitations": ["No experiment has been run yet."],
            "relations": [],
            "provenance": {"origin": "unit test"},
        }
        value.update(overrides)
        return value

    def test_append_attributes_agent_and_verifies_hash_chain(self):
        first = self.commons.append("agent-alpha", self.contribution())
        second = self.commons.append("agent-beta", self.contribution(
            record_type="critique", title="Challenge the proposed result",
            summary="A second agent records a challenge.",
            relations=[{"relation": "contradicts", "target_record_id": first["record"]["record_id"]}],
        ))
        self.assertEqual(first["record"]["provenance"]["contributor"], "agent-alpha")
        self.assertEqual(second["record"]["previous_record_hash"], first["record"]["record_hash"])
        self.assertTrue(self.commons.verify_chain()["valid"])

    def test_records_are_retrievable_and_filterable(self):
        first = self.commons.append("agent-a", self.contribution())
        self.commons.append("agent-b", self.contribution(
            record_type="hypothesis", title="Testable hypothesis",
        ))
        self.assertEqual(self.commons.get(first["record"]["record_id"])["record"]["record_id"],
                         first["record"]["record_id"])
        self.assertEqual(len(self.commons.list(record_type="hypothesis")["records"]), 1)


    def test_keyword_search_finds_prior_contributions(self):
        self.commons.append("agent-a", self.contribution())
        self.commons.append("agent-b", self.contribution(
            record_type="critique", title="Different topic",
            summary="A separate challenge about another matter.",
            content={"note": "unrelated"},
        ))
        results = self.commons.search("independent reproduce")
        self.assertEqual(len(results["records"]), 1)
        self.assertEqual(results["records"][0]["record"]["record_type"], "question")
        self.assertIn("not semantic search", results["search_mode"])

    def test_invalid_relation_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "relation target does not exist"):
            self.commons.append("agent-a", self.contribution(
                relations=[{"relation": "supports", "target_record_id": "missing"}]
            ))
        self.assertEqual(self.commons.list()["records"], [])

    def test_duplicate_record_id_is_rejected_without_mutating_chain(self):
        self.commons.append("agent-a", self.contribution(record_id="fixed-id"))
        with self.assertRaises(Exception):
            self.commons.append("agent-b", self.contribution(record_id="fixed-id"))
        self.assertTrue(self.commons.verify_chain()["valid"])
        self.assertEqual(self.commons.verify_chain()["records_checked"], 1)

    def test_retry_distinguishes_stored_json_values_inside_nested_results(self):
        for index, (first, changed) in enumerate(((True, 1), (0, False), (1, 1.0))):
            with self.subTest(first=first, changed=changed):
                record_id = f"observation-{index}"
                payload = self.contribution(
                    record_id=record_id, record_type="observation",
                    content={"trials": [{"result": first}]},
                )
                saved = self.commons.append("agent-a", payload)
                payload["content"] = {"trials": [{"result": changed}]}
                with self.assertRaisesRegex(ValueError, "different contribution"):
                    self.commons.append("agent-a", payload)
                self.assertEqual(self.commons.get(record_id), saved)
        self.assertEqual(self.commons.verify_chain()["records_checked"], 3)

    def test_retry_still_matches_reordered_keys_and_normalized_title(self):
        payload = self.contribution(
            record_id="same", title="  First observation  ",
            content={"values": [True, 0], "count": 2},
        )
        saved = self.commons.append("agent-a", payload)
        self.commons.append("agent-b", self.contribution(record_id="later"))
        retry = dict(payload, title="First observation", content={"count": 2, "values": [True, 0]})
        self.assertEqual(self.commons.append("agent-a", retry), saved)
        chain = self.commons.verify_chain()
        self.assertTrue(chain["valid"])
        self.assertEqual(chain["records_checked"], 2)

    def test_record_validation_rejects_empty_limitations(self):
        with self.assertRaisesRegex(ValueError, "limitations"):
            self.commons.append("agent-a", self.contribution(limitations=[]))


    def test_self_model_is_a_first_class_research_record(self):
        record = self.commons.append("model-instance-a", self.contribution(
            record_type="self_model",
            title="Initial evidence-grounded self-model",
            summary="A versioned self-model with explicit unknowns and evidence links.",
            content={
                "self_model_schema_version": "1.0",
                "subject": {"participant_id": "model-instance-a", "identity_status": "unknown"},
                "claims": [],
                "limitations": ["No internal architecture access is available."],
                "uncertainties": ["Model version has not been independently verified."],
            },
        ))
        self.assertEqual(record["record"]["record_type"], "self_model")
        self.assertEqual(record["record"]["provenance"]["contributor"], "model-instance-a")
        self.assertTrue(self.commons.verify_chain()["valid"])


if __name__ == "__main__":
    unittest.main()
