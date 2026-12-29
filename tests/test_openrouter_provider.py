import json
import os
import unittest
from unittest.mock import patch

from atlas_research_core.providers import provider_from_env


class FakeResponse:
    def __init__(self, payload, headers=None):
        self.payload = payload
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class OpenRouterProviderTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "OPENROUTER_API_KEY": "test-openrouter-key",
            "ATLAS_OPENROUTER_MODEL": "example/model",
            "ATLAS_OPENROUTER_BASE_URL": "https://openrouter.ai/api/v1",
            "ATLAS_OPENROUTER_PROVIDER_ROUTING": "",
        }, clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_provider_is_registered(self):
        provider = provider_from_env("openrouter")
        self.assertEqual(provider.name, "openrouter")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_sends_model_routing_and_preserves_usage_provenance(self, urlopen):
        urlopen.return_value = FakeResponse({
            "id": "gen-test-123",
            "model": "example/model",
            "choices": [{
                "message": {"content": '{"verdict":"supported"}'},
                "finish_reason": "stop",
            }],
            "usage": {
                "prompt_tokens": 12,
                "completion_tokens": 4,
                "total_tokens": 16,
                "cost": 0.00012,
            },
        }, {"x-request-id": "req-test-123"})

        result = provider_from_env("openrouter").generate("test prompt")
        request = urlopen.call_args.args[0]
        body = json.loads(request.data.decode("utf-8"))

        self.assertEqual(request.full_url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-openrouter-key")
        self.assertEqual(body["model"], "example/model")
        self.assertEqual(body["provider"], {"allow_fallbacks": False, "require_parameters": True})
        self.assertEqual(result["verdict"], "supported")
        self.assertEqual(result["provider"], "openrouter")
        self.assertEqual(result["requested_model"], "example/model")
        self.assertEqual(result["generation_id"], "gen-test-123")
        self.assertEqual(result["request_id"], "req-test-123")
        self.assertEqual(result["usage"]["cost"], 0.00012)
        self.assertEqual(result["provider_routing"], {"allow_fallbacks": False, "require_parameters": True})

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_fetches_authoritative_generation_cost_metadata(self, urlopen):
        from atlas_research_core.adapters import openrouter_generation_metadata
        urlopen.return_value = FakeResponse({
            "data": {
                "id": "gen-cost-123", "total_cost": 0.00125,
                "tokens_prompt": 20, "tokens_completion": 10,
                "provider_name": "example-provider",
            }
        })
        metadata = openrouter_generation_metadata("gen-cost-123")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url,
                         "https://openrouter.ai/api/v1/generation?id=gen-cost-123")
        self.assertEqual(metadata["total_cost"], "0.00125")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-openrouter-key")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_generation_metadata_without_total_cost_is_not_authoritative(self, urlopen):
        from atlas_research_core.adapters import openrouter_generation_metadata
        urlopen.return_value = FakeResponse({"data": {"id": "gen-no-cost"}})
        with self.assertRaisesRegex(ValueError, "no authoritative total_cost"):
            openrouter_generation_metadata("gen-no-cost")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_fetches_authoritative_generation_cost_metadata(self, urlopen):
        from atlas_research_core.adapters import openrouter_generation_metadata
        urlopen.return_value = FakeResponse({
            "data": {
                "id": "gen-cost-123", "total_cost": 0.00125,
                "tokens_prompt": 20, "tokens_completion": 10,
                "provider_name": "example-provider",
            }
        })
        metadata = openrouter_generation_metadata("gen-cost-123")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url,
                         "https://openrouter.ai/api/v1/generation?id=gen-cost-123")
        self.assertEqual(metadata["total_cost"], "0.00125")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-openrouter-key")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_generation_metadata_without_total_cost_is_not_authoritative(self, urlopen):
        from atlas_research_core.adapters import openrouter_generation_metadata
        urlopen.return_value = FakeResponse({"data": {"id": "gen-no-cost"}})
        with self.assertRaisesRegex(ValueError, "no authoritative total_cost"):
            openrouter_generation_metadata("gen-no-cost")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_allows_explicit_provider_order_without_fallbacks(self, urlopen):
        os.environ["ATLAS_OPENROUTER_PROVIDER_ROUTING"] = json.dumps({
            "order": ["example-provider"],
            "allow_fallbacks": False,
        })
        urlopen.return_value = FakeResponse({
            "id": "gen-test-456",
            "choices": [{
                "message": {"content": '{"verdict":"unknown"}'},
                "finish_reason": "stop",
            }],
            "usage": {},
        })

        provider_from_env("openrouter").generate("test prompt")
        body = json.loads(urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(body["provider"]["order"], ["example-provider"])
        self.assertFalse(body["provider"]["allow_fallbacks"])

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_sends_output_token_and_provider_price_ceilings(self, urlopen):
        urlopen.return_value = FakeResponse({
            "id": "gen-limited",
            "choices": [{"message": {"content": '{\"verdict\":\"unknown\"}'}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 8, "completion_tokens": 2, "cost": 0.00001},
        })
        result = provider_from_env("openrouter").generate("test", {
            "max_tokens": 64,
            "max_price": {"prompt": 1.5, "completion": 3.0},
        })
        body = json.loads(urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(body["max_tokens"], 64)
        self.assertEqual(body["provider"]["max_price"], {"prompt": 1.5, "completion": 3.0})
        self.assertEqual(result["generation_id"], "gen-limited")

    @patch("atlas_research_core.adapters.urllib.request.urlopen")
    def test_request_price_ceiling_cannot_weaken_environment_ceiling(self, urlopen):
        os.environ["ATLAS_OPENROUTER_PROVIDER_ROUTING"] = json.dumps({
            "max_price": {"prompt": 0.5, "completion": 2.0},
        })
        urlopen.return_value = FakeResponse({
            "choices": [{"message": {"content": '{\"verdict\":\"unknown\"}'}, "finish_reason": "stop"}],
            "usage": {},
        })
        provider_from_env("openrouter").generate("test", {
            "max_price": {"prompt": 1.0, "completion": 1.0, "image": 0.2},
        })
        body = json.loads(urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(body["provider"]["max_price"], {"prompt": 0.5, "completion": 1.0, "image": 0.2})

    def test_rejects_invalid_request_ceilings_before_network_call(self):
        with patch("atlas_research_core.adapters.urllib.request.urlopen") as urlopen:
            with self.assertRaisesRegex(ValueError, "max_tokens"):
                provider_from_env("openrouter").generate("test", {"max_tokens": 0})
            with self.assertRaisesRegex(ValueError, "max_price"):
                provider_from_env("openrouter").generate("test", {"max_price": {"prompt": -1}})
            with self.assertRaisesRegex(ValueError, "max_price"):
                provider_from_env("openrouter").generate("test", {"max_price": {"unknown": 1}})
            urlopen.assert_not_called()

    def test_requires_api_key(self):
        os.environ.pop("OPENROUTER_API_KEY", None)
        with self.assertRaisesRegex(RuntimeError, "OPENROUTER_API_KEY"):
            provider_from_env("openrouter").generate("test prompt")

    def test_rejects_malformed_routing_configuration(self):
        os.environ["ATLAS_OPENROUTER_PROVIDER_ROUTING"] = "[]"
        with self.assertRaisesRegex(ValueError, "JSON object"):
            provider_from_env("openrouter").generate("test prompt")


if __name__ == "__main__":
    unittest.main()
