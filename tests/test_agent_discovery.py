"""Keep machine discovery, tool inventory, and task routing in sync."""
import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AgentDiscoveryTests(unittest.TestCase):
    def test_packaged_discovery_matches_repository_manifest(self):
        root = json.loads((ROOT / "DISCOVERY.json").read_text(encoding="utf-8"))
        packaged = json.loads(
            (ROOT / "atlas_research_core/resources/DISCOVERY.json").read_text(encoding="utf-8")
        )
        self.assertEqual(root, packaged)

    def test_packaged_agent_entry_files_match_repository(self):
        for name in ("AGENTS.md", "AI_CORE_INDEX.json"):
            with self.subTest(path=name):
                root = (ROOT / name).read_text(encoding="utf-8")
                bundled = (ROOT / "atlas_research_core/resources" / name).read_text(encoding="utf-8")
                self.assertEqual(root, bundled)

    def test_packaged_record_schema_matches_repository(self):
        root = (ROOT / "ATLAS_RESEARCH_RECORD_SCHEMA.json").read_text(encoding="utf-8")
        bundled = (ROOT / "atlas_research_core/resources/ATLAS_RESEARCH_RECORD_SCHEMA.json").read_text(encoding="utf-8")
        self.assertEqual(root, bundled)


    def test_packaged_self_investigation_resources_match_repository(self):
        for name in ("SELF_INVESTIGATION_PROTOCOL.md", "SELF_MODEL_SCHEMA.json"):
            with self.subTest(path=name):
                root = (ROOT / name).read_text(encoding="utf-8")
                bundled = (ROOT / "atlas_research_core/resources" / name).read_text(encoding="utf-8")
                self.assertEqual(root, bundled)
        manifest = json.loads((ROOT / "DISCOVERY.json").read_text(encoding="utf-8"))
        for name in ("SELF_INVESTIGATION_PROTOCOL.md", "SELF_MODEL_SCHEMA.json"):
            self.assertIn(name, manifest["mcp_resources"])

    def test_manifest_lists_exact_mcp_tools(self):
        manifest = json.loads((ROOT / "DISCOVERY.json").read_text(encoding="utf-8"))
        tree = ast.parse((ROOT / "atlas_research_core/mcp_server.py").read_text(encoding="utf-8"))
        actual = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            if any(
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and isinstance(decorator.func.value, ast.Name)
                and decorator.func.value.id == "mcp"
                and decorator.func.attr == "tool"
                for decorator in node.decorator_list
            ):
                actual.append(node.name)
        self.assertCountEqual(manifest["mcp_tools"], actual)

    def test_every_task_route_resolves(self):
        index = json.loads((ROOT / "AI_CORE_INDEX.json").read_text(encoding="utf-8"))
        for route in index["task_routes"]:
            for relative in route["read"]:
                with self.subTest(task=route["task"], path=relative):
                    self.assertTrue((ROOT / relative).exists(), relative)

    def test_declared_console_commands_are_installed_entry_points(self):
        from importlib.metadata import entry_points
        manifest = json.loads((ROOT / "DISCOVERY.json").read_text(encoding="utf-8"))
        declared = {
            manifest["mcp_command"], manifest["api_command"],
            manifest["research_cli_command"], manifest["evaluator_command"],
            *manifest["worker_commands"], *manifest["legacy_local_commands"],
        }
        installed = {ep.name for ep in entry_points(group="console_scripts")}
        self.assertTrue(declared <= installed, sorted(declared - installed))

    def test_agent_skill_is_discoverable_and_actionable(self):
        manifest = json.loads((ROOT / "DISCOVERY.json").read_text(encoding="utf-8"))
        skill_path = ROOT / manifest["agent_skill"]
        self.assertTrue(skill_path.is_file())
        content = skill_path.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\nname: atlas-research\n"))
        for required in (
            "ATLAS_AGENT_API_URL", "ATLAS_AGENT_ID", "ATLAS_AGENT_TOKEN",
            "atlas_create_objective", "atlas_claim_experiment",
            "atlas_submit_experiment_result", "atlas_get_objective",
            "operator authorization", "replicate",
        ):
            with self.subTest(required=required):
                self.assertIn(required, content)

    def test_model_specific_guides_defer_to_canonical_contract(self):
        guides = ["CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"]
        for relative in guides:
            with self.subTest(path=relative):
                content = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn("AGENTS.md", content)
                self.assertIn("DISCOVERY.json", content)


if __name__ == "__main__":
    unittest.main()
