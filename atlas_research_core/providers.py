"""Provider contracts and explicit provider selection for Atlas workers.

Providers are replaceable adapters. The Atlas core depends on this protocol,
not on a specific model vendor. A demo provider is synthetic and never counts
as model inference.
"""
from __future__ import annotations

import os
from importlib.metadata import entry_points
from typing import Any, Protocol

from .adapters import demo, openai_compatible, openrouter, openrouter_reconcile_cost, resolve_inference_settings


class ModelProvider(Protocol):
    name: str

    def generate(self, prompt: str, settings: dict[str, Any] | None = None) -> dict[str, Any]:
        """Return a structured model response plus provider metadata."""


class FunctionProvider:
    def __init__(self, name: str, function, reconcile_function=None):
        self.name = name
        self._function = function
        if reconcile_function is not None:
            self.reconcile_cost = reconcile_function

    def generate(self, prompt: str, settings: dict[str, Any] | None = None) -> dict[str, Any]:
        if settings is not None and not isinstance(settings, dict):
            raise ValueError("provider settings must be a JSON object")
        settings = dict(settings or {})
        execution_context = settings.pop("_atlas_execution", None)
        unsupported = set(settings) - {"temperature", "max_tokens", "max_price"}
        if unsupported:
            raise ValueError("unsupported provider settings: " + ", ".join(sorted(unsupported)))
        temperature = settings.get("temperature")
        max_tokens = settings.get("max_tokens")
        max_price = settings.get("max_price")
        resolved = resolve_inference_settings(temperature, max_tokens, max_price)
        if execution_context is not None:
            if not isinstance(execution_context, dict):
                raise ValueError("_atlas_execution must be an object")
            attempt_id = execution_context.get("attempt_id")
            if not isinstance(attempt_id, str) or len(attempt_id) != 32 or any(
                char not in "0123456789abcdef" for char in attempt_id
            ):
                raise ValueError("_atlas_execution requires a valid attempt_id")
            resolved["atlas_execution"] = {"attempt_id": attempt_id}
        result = self._function(prompt, resolved)
        if not isinstance(result, dict):
            raise TypeError(f"provider {self.name!r} returned a non-object response")
        return result


def provider_from_env(name: str | None = None) -> ModelProvider:
    """Resolve a provider explicitly; never silently substitute a synthetic model."""
    selected = (name or os.getenv("ATLAS_PROVIDER", "openai-compatible")).strip().lower()
    providers = {
        "openai-compatible": FunctionProvider("openai-compatible", openai_compatible),
        "openrouter": FunctionProvider("openrouter", openrouter, openrouter_reconcile_cost),
        "demo": FunctionProvider("demo-synthetic", demo),
    }
    if selected in providers:
        return providers[selected]
    for entry_point in entry_points(group="atlas.providers"):
        if entry_point.name == selected:
            factory = entry_point.load()
            provider = factory()
            if not callable(getattr(provider, "generate", None)):
                raise TypeError(f"provider plugin {selected!r} must implement generate(prompt, settings)")
            return provider
    available = sorted(set(providers) | {ep.name for ep in entry_points(group="atlas.providers")})
    raise ValueError(f"unknown provider {selected!r}; available providers: {', '.join(available)}")
