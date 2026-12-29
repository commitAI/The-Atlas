import json
import unittest
from unittest.mock import patch

try:
    from atlas_research_core import mcp_server
except ImportError as exc:  # optional dependency is intentionally optional
    mcp_server = None
    MCP_IMPORT_ERROR = exc
else:
    MCP_IMPORT_ERROR = None


@unittest.skipIf(mcp_server is None, f"optional MCP dependency unavailable: {MCP_IMPORT_ERROR}")
class MCPServerTests(unittest.TestCase):
    def test_lists_bundled_documents(self):
        names = mcp_server.atlas_list_documents()
        self.assertIn("README.md", names)
        self.assertIn("ATLAS_RESEARCH_RECORD_SCHEMA.json", names)
        self.assertIn("SELF_INVESTIGATION_PROTOCOL.md", names)
        self.assertIn("SELF_MODEL_SCHEMA.json", names)
        self.assertEqual(names, ["AGENTS.md", "AI_CORE_INDEX.json", "ATLAS_RESEARCH_RECORD_SCHEMA.json", "DISCOVERY.json", "README.md", "SELF_INVESTIGATION_PROTOCOL.md", "SELF_MODEL_SCHEMA.json"])

    def test_runtime_capability_inventory_matches_manifest(self):
        capabilities = mcp_server.atlas_capabilities()
        manifest = json.loads(mcp_server.atlas_read_document("DISCOVERY.json"))
        self.assertCountEqual(
            manifest["mcp_tools"],
            capabilities["operations"] + capabilities["discovery_tools"],
        )

    def test_manifest_resource_inventory_matches_mcp_allowlist(self):
        manifest = json.loads(mcp_server.atlas_read_document("DISCOVERY.json"))
        self.assertEqual(manifest["mcp_resources"], mcp_server.atlas_list_documents())

    def test_reads_canonical_agent_entry_files(self):
        instructions = mcp_server.atlas_read_document("AGENTS.md")
        index = mcp_server.atlas_read_document("AI_CORE_INDEX.json")
        self.assertIn("## Start here", instructions)
        self.assertIn("task_routes", index)

    def test_reads_bundled_readme(self):
        text = mcp_server.atlas_read_document("README.md")
        self.assertIn("AI-native research environment", text)

    def test_capabilities_expose_executable_operations(self):
        capabilities = mcp_server.atlas_capabilities()
        self.assertIn("atlas_create_objective", capabilities["operations"])
        self.assertIn("atlas_evaluate_experiment", capabilities["operations"])
        self.assertIn("atlas_get_artifact", capabilities["operations"])
        self.assertIn("atlas_record_preflight", capabilities["operations"])
        self.assertIn("atlas_propose_hypothesis", capabilities["operations"])
        self.assertIn("atlas_challenge_hypothesis", capabilities["operations"])
        self.assertIn("atlas_record_replication", capabilities["operations"])
        self.assertIn("atlas_read_document", capabilities["discovery_tools"])
        self.assertIn("arbitrary code execution", capabilities["not_provided"])

    @patch.object(mcp_server, "_api_request")
    @patch.object(mcp_server, "_existing_record")
    def test_challenge_tool_checks_hypothesis_and_posts_linked_critique(self, existing, request):
        existing.return_value = {"record_type": "hypothesis"}
        request.return_value = {"sequence": 2}
        result = mcp_server.atlas_challenge_hypothesis(
            "hypothesis-1", "Prompt length is a confound.",
            '["Longer prompt","Different format"]',
            "Use a length-matched control.", '["No data collected."]',
        )
        self.assertEqual(result, {"sequence": 2})
        existing.assert_called_once_with("hypothesis-1", "hypothesis")
        payload = request.call_args.args[2]
        self.assertEqual(payload["record_type"], "critique")
        self.assertEqual(payload["relations"][0], {
            "relation": "contradicts", "target_record_id": "hypothesis-1"
        })

    @patch.object(mcp_server, "_api_request")
    @patch.object(mcp_server, "_existing_record")
    def test_replication_tool_preserves_failed_outcome(self, existing, request):
        existing.return_value = {"record_type": "hypothesis"}
        request.return_value = {"sequence": 3}
        mcp_server.atlas_record_replication(
            "hypothesis-1", "execution-1", "failed_to_replicate", '{"sample": 24}',
            '{"effect": 0}', '["One task was excluded."]',
            '["Single replication."]',
        )
        payload = request.call_args.args[2]
        self.assertEqual(payload["record_type"], "replication")
        self.assertEqual(payload["content"]["outcome"], "failed_to_replicate")
        self.assertEqual(payload["relations"][0]["relation"], "fails_to_replicate")

    @patch.object(mcp_server, "_api_request")
    def test_challenge_tool_rejects_non_hypothesis_target(self, request):
        request.return_value = {"record": {"record_type": "question"}}
        with self.assertRaisesRegex(ValueError, "existing hypothesis"):
            mcp_server.atlas_challenge_hypothesis(
                "question-1", "Challenge", '["Alternative"]',
                "A discriminating test", '["Not tested"]',
            )
        request.assert_called_once_with("GET", "/v1/research/records/question-1")

    def test_overview_does_not_claim_scientific_independence(self):
        overview = mcp_server.atlas_overview()
        self.assertIn("evidence-grounded self-models", overview["purpose"])
        self.assertNotIn("independent evaluation", overview["purpose"])
        self.assertEqual(overview["start_here"], ["DISCOVERY.json", "AGENTS.md", "AI_CORE_INDEX.json"])
        self.assertIn("SELF_INVESTIGATION_PROTOCOL.md", overview["read_on_demand"])
        self.assertIn("SELF_MODEL_SCHEMA.json", overview["read_on_demand"])

    def test_artifact_tool_rejects_invalid_digest_before_network_access(self):
        with self.assertRaisesRegex(ValueError, "64-character"):
            mcp_server.atlas_get_artifact("../not-a-digest")

    def test_rejects_unlisted_document(self):
        with self.assertRaises(ValueError):
            mcp_server.atlas_read_document("../pyproject.toml")

    def test_rejects_missing_bundled_document(self):
        original = mcp_server.DOCUMENTS
        try:
            mcp_server.DOCUMENTS = original | {"MISSING.md"}
            with self.assertRaisesRegex(ValueError, "not bundled"):
                mcp_server.atlas_read_document("MISSING.md")
        finally:
            mcp_server.DOCUMENTS = original

    def test_record_preflight_requires_record_hash(self):
        record = {
            "schema_version": "1.0", "record_id": "r1", "record_type": "question",
            "created_utc": "2026-12-28T00:00:00Z", "title": "Q", "summary": "S",
            "content": {}, "provenance": {}, "limitations": ["not assessed"],
            "relations": [], "previous_record_hash": None, "record_hash": "",
        }
        result = mcp_server.atlas_record_preflight(json.dumps(record))
        self.assertFalse(result["valid"])
        self.assertTrue(any("record_hash must be a 64-character" in error for error in result["errors"]))

    def test_record_preflight_rejects_invalid_json(self):
        result = mcp_server.atlas_record_preflight("{")
        self.assertFalse(result["valid"])
        self.assertIn("json_parse", result["checks"])

    def test_record_preflight_rejects_non_object(self):
        result = mcp_server.atlas_record_preflight("[]")
        self.assertFalse(result["valid"])

    def test_record_preflight_checks_required_fields(self):
        result = mcp_server.atlas_record_preflight(json.dumps({"record_type": "unknown"}))
        self.assertFalse(result["valid"])
        self.assertTrue(any("Missing required fields" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
