"""Regression tests for the bounded live provider connectivity check."""
import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "live_provider_smoke.py"
SPEC = importlib.util.spec_from_file_location("atlas_live_provider_smoke", SCRIPT)
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


class LiveProviderSmokeTests(unittest.TestCase):
    def test_validates_models_and_returns_informational_cost_estimate(self):
        models = {"openai": ["example-model"]}
        prices = {"openai": {"example-model": {
            "input_per_million": 2.0, "output_per_million": 8.0,
        }}}
        selected, estimate = smoke.validate_config(models, prices)
        self.assertEqual(selected, [("openai", "example-model")])
        self.assertAlmostEqual(estimate, (2000 * 2 + 128 * 8) / 1_000_000)
        # This is an estimate, not a hard spending cap; there is no implicit budget variable.

    def test_rejects_empty_model_selection(self):
        with self.assertRaisesRegex(SystemExit, "Select at least one"):
            smoke.validate_config({}, {})

    def test_rejects_duplicate_model_ids(self):
        with self.assertRaisesRegex(SystemExit, "duplicate model"):
            smoke.validate_config({"openai": ["m", "m"]}, {"openai": {"m": {
                "input_per_million": 0, "output_per_million": 0,
            }}})

    def test_rejects_missing_or_invalid_prices(self):
        with self.assertRaisesRegex(SystemExit, "Missing price"):
            smoke.validate_config({"openai": ["m"]}, {})
        for invalid in (-1, float("nan"), True, "1"):
            with self.subTest(price=invalid):
                with self.assertRaisesRegex(SystemExit, "non-negative number"):
                    smoke.validate_config({"openai": ["m"]}, {"openai": {"m": {
                        "input_per_million": invalid, "output_per_million": 0,
                    }}})

    def test_enforces_model_count_limit(self):
        models = {"openai": [f"m{i}" for i in range(smoke.MAX_MODELS + 1)]}
        prices = {"openai": {m: {"input_per_million": 0, "output_per_million": 0}
                             for m in models["openai"]}}
        with self.assertRaisesRegex(SystemExit, "At most"):
            smoke.validate_config(models, prices)

    @patch.dict(os.environ, {"GOOGLE_API_KEY": "test-secret"}, clear=True)
    @patch.object(smoke, "post_json")
    def test_google_key_is_sent_in_header_not_query_string(self, post_json):
        post_json.return_value = (
            '{"candidates":[{"content":{"parts":[{"text":"READY"}]}}],'
            '"usageMetadata":{"promptTokenCount":3,"candidatesTokenCount":1}}',
            {"candidates": [{"content": {"parts": [{"text": "READY"}]}}],
             "usageMetadata": {"promptTokenCount": 3, "candidatesTokenCount": 1}},
            "request-1", 12, None,
        )
        result = smoke.call_model("google", "example-model")
        args, kwargs = post_json.call_args
        self.assertNotIn("test-secret", args[0])
        self.assertEqual(args[1]["x-goog-api-key"], "test-secret")
        self.assertEqual(result["response_text"], "READY")
        self.assertEqual(result["http_status"], 200)


if __name__ == "__main__":
    unittest.main()
