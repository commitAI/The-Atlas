import json
import unittest
from unittest.mock import patch

from atlas_research_core.adapters import openrouter, openrouter_reconcile_cost
from atlas_research_core.billing import validate_cost_evidence
from atlas_research_core.providers import FunctionProvider, provider_from_env


class ProviderTests(unittest.TestCase):
    def test_openrouter_sends_durable_attempt_id_as_string_metadata(self):
        class FakeResponse:
            headers = {"x-request-id": "request-123"}
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps({
                    "id": "gen-atlas-test",
                    "model": "vendor/model",
                    "choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 1, "completion_tokens": 1},
                }).encode()

        with patch.dict("os.environ", {
            "OPENROUTER_API_KEY": "test-key",
            "ATLAS_OPENROUTER_MODEL": "vendor/model",
            "ATLAS_OPENROUTER_BASE_URL": "https://openrouter.example/api/v1",
        }):
            with patch("atlas_research_core.adapters.urllib.request.urlopen",
                       return_value=FakeResponse()) as mocked:
                provider = FunctionProvider("openrouter", openrouter, openrouter_reconcile_cost)
                result = provider.generate(
                    "test prompt", {"_atlas_execution": {"attempt_id": "a" * 32}}
                )
        request = mocked.call_args.args[0]
        body = json.loads(request.data.decode())
        self.assertEqual(body["metadata"], {"atlas_attempt_id": "a" * 32})
        self.assertEqual(result["generation_id"], "gen-atlas-test")
        self.assertEqual(result["request_id"], "request-123")
        self.assertTrue(callable(provider.reconcile_cost))

    def test_function_provider_passes_atlas_attempt_context_to_adapter(self):
        captured = {}
        def adapter(prompt, settings):
            captured.update(settings)
            return {"ok": True}
        provider = FunctionProvider("context-test", adapter)
        provider.generate("test", {"_atlas_execution": {"attempt_id": "a" * 32}})
        self.assertEqual(captured["atlas_execution"]["attempt_id"], "a" * 32)
        self.assertNotIn("_atlas_execution", captured)


    def test_provider_without_billing_capability_remains_generation_only(self):
        provider = FunctionProvider("generation-only", lambda prompt, settings: {"ok": True})
        self.assertFalse(callable(getattr(provider, "reconcile_cost", None)))

    @patch("atlas_research_core.adapters.openrouter_generation_metadata")
    def test_openrouter_reconciliation_binds_operator_reference_to_attempt(self, lookup):
        lookup.return_value = {
            "id": "gen-test-1", "total_cost": "0.003",
            "request_id": "req-test-1",
            "metadata": {"atlas_attempt_id": "a" * 32},
        }
        provider = provider_from_env("openrouter")
        evidence = provider.reconcile_cost(
            {}, {"attempt_id": "a" * 32, "provider": "openrouter"}, "gen-test-1"
        )
        normalized = validate_cost_evidence(
            evidence, provider="openrouter",
            attempt={"attempt_id": "a" * 32, "provider": "openrouter"},
            operator_reference="gen-test-1",
        )
        self.assertEqual(normalized["cost_usd"], "0.003")
        self.assertEqual(normalized["request_id"], "req-test-1")

    def test_demo_provider_is_explicitly_synthetic(self):
        provider = provider_from_env("demo")
        result = provider.generate("test")
        self.assertEqual(provider.name, "demo-synthetic")
        self.assertEqual(result["provider"], "synthetic")
        self.assertIn("SYNTHETIC PLACEHOLDER", result["explanation"])

    def test_unknown_provider_does_not_fall_back_to_demo(self):
        with self.assertRaisesRegex(ValueError, "unknown provider"):
            provider_from_env("not-installed")

    def test_provider_rejects_unrecognized_settings(self):
        provider = FunctionProvider("test", lambda prompt, settings: {"ok": True})
        with self.assertRaisesRegex(ValueError, "unsupported provider settings"):
            provider.generate("test", {"unreviewed_option": True})


if __name__ == "__main__":
    unittest.main()
