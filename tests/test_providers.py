import unittest

from atlas_research_core.providers import FunctionProvider, provider_from_env


class ProviderTests(unittest.TestCase):
    def test_function_provider_passes_atlas_attempt_context_to_adapter(self):
        captured = {}
        def adapter(prompt, settings):
            captured.update(settings)
            return {"ok": True}
        provider = FunctionProvider("context-test", adapter)
        provider.generate("test", {"_atlas_execution": {"attempt_id": "a" * 32}})
        self.assertEqual(captured["atlas_execution"]["attempt_id"], "a" * 32)
        self.assertNotIn("_atlas_execution", captured)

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
