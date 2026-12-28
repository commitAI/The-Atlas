import json
import unittest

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
        self.assertEqual(names, ["AGENTS.md", "AI_CORE_INDEX.json", "ATLAS_RESEARCH_RECORD_SCHEMA.json", "DISCOVERY.json", "README.md"])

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
        self.assertIn("agent-operated research instrument", text)

    def test_capabilities_expose_executable_operations(self):
        capabilities = mcp_server.atlas_capabilities()
        self.assertIn("atlas_create_objective", capabilities["operations"])
        self.assertIn("atlas_evaluate_experiment", capabilities["operations"])
        self.assertIn("atlas_get_artifact", capabilities["operations"])
        self.assertIn("atlas_record_preflight", capabilities["operations"])
        self.assertIn("atlas_read_document", capabilities["discovery_tools"])
        self.assertIn("arbitrary code execution", capabilities["not_provided"])

    def test_overview_does_not_claim_scientific_independence(self):
        overview = mcp_server.atlas_overview()
        self.assertIn("separately leased evaluator workflow", overview["purpose"])
        self.assertNotIn("independent evaluation", overview["purpose"])
        self.assertEqual(overview["start_here"], ["DISCOVERY.json", "AGENTS.md", "AI_CORE_INDEX.json"])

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
