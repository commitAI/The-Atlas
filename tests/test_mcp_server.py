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
        self.assertEqual(names, ["ATLAS_RESEARCH_RECORD_SCHEMA.json", "DISCOVERY.json", "README.md"])

    def test_reads_bundled_readme(self):
        text = mcp_server.atlas_read_document("README.md")
        self.assertIn("agent-operated research instrument", text)

    def test_capabilities_expose_executable_operations(self):
        capabilities = mcp_server.atlas_capabilities()
        self.assertIn("atlas_create_objective", capabilities["operations"])
        self.assertIn("atlas_evaluate_experiment", capabilities["operations"])
        self.assertIn("atlas_get_artifact", capabilities["operations"])
        self.assertIn("arbitrary code execution", capabilities["not_provided"])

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
