import json
import unittest
from unittest.mock import patch

from atlas_research_core.openrouter_catalog import (
    filter_models, list_models, normalize_model,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class OpenRouterCatalogueTests(unittest.TestCase):
    @patch("atlas_research_core.openrouter_catalog.urllib.request.urlopen")
    def test_fetches_public_catalogue_without_authorization(self, urlopen):
        urlopen.return_value = FakeResponse({"data": [{
            "id": "vendor/model-a",
            "name": "Model A",
            "context_length": 128000,
            "architecture": {
                "input_modalities": ["text", "image"],
                "output_modalities": ["text"],
            },
            "supported_parameters": ["temperature", "response_format"],
            "pricing": {"prompt": "0.000001", "completion": "0.000002", "request": "0.01", "image": "0.02"},
        }]})

        models = list_models()
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://openrouter.ai/api/v1/models")
        self.assertIsNone(request.get_header("Authorization"))
        self.assertEqual(models[0]["id"], "vendor/model-a")
        self.assertEqual(models[0]["context_length"], 128000)
        self.assertEqual(models[0]["pricing"]["prompt_usd_per_million_tokens"], 1.0)
        self.assertEqual(models[0]["pricing"]["completion_usd_per_million_tokens"], 2.0)
        self.assertEqual(models[0]["pricing"]["request_usd"], 0.01)
        self.assertEqual(models[0]["pricing"]["image_usd"], 0.02)
        self.assertEqual(models[0]["input_modalities"], ["text", "image"])

    def test_variable_price_is_not_reported_as_zero(self):
        model = normalize_model({"id": "vendor/variable", "pricing": {"prompt": "-1"}})
        self.assertIsNone(model["pricing"]["prompt_usd_per_million_tokens"])

    def test_filter_is_case_insensitive_and_deterministic(self):
        models = [
            normalize_model({"id": "z/model", "name": "Zeta"}),
            normalize_model({"id": "a/model", "name": "Alpha"}),
        ]
        self.assertEqual([m["id"] for m in filter_models(models, "ALPHA")], ["a/model"])
        self.assertEqual([m["id"] for m in filter_models(models, limit=1)], ["a/model"])

    def test_rejects_invalid_catalogue_shape(self):
        with patch("atlas_research_core.openrouter_catalog.urllib.request.urlopen",
                   return_value=FakeResponse({"models": []})):
            with self.assertRaisesRegex(ValueError, "data array"):
                list_models()

    def test_rejects_non_http_base_url(self):
        with self.assertRaisesRegex(ValueError, "HTTP or HTTPS"):
            list_models(base_url="file:///tmp")


if __name__ == "__main__":
    unittest.main()
