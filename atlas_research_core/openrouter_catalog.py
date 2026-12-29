"""Read-only discovery of OpenRouter's live model catalogue.

The public /models endpoint does not require an API key and does not perform
inference. Pricing is indicative catalogue metadata; actual charges must be
read from an inference response or OpenRouter generation record.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation
from typing import Any


DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"


def _price_per_million(value: Any) -> float | None:
    """Convert a USD-per-token catalogue price to USD per million tokens.

    OpenRouter uses negative sentinel values for variable/unknown prices.
    Those are deliberately represented as None, not as a real price.
    """
    if value is None:
        return None
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    if not price.is_finite() or price < 0:
        return None
    return float(price * Decimal(1_000_000))


def _price_usd(value: Any) -> float | None:
    """Parse a direct USD-per-request or USD-per-image price."""
    if value is None:
        return None
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    if not price.is_finite() or price < 0:
        return None
    return float(price)


def normalize_model(item: dict[str, Any]) -> dict[str, Any]:
    """Return stable, useful catalogue fields without inventing missing data."""
    model_id = item.get("id")
    if not isinstance(model_id, str) or not model_id.strip():
        raise ValueError("OpenRouter model entry is missing a valid id")

    pricing = item.get("pricing")
    pricing = pricing if isinstance(pricing, dict) else {}
    architecture = item.get("architecture")
    architecture = architecture if isinstance(architecture, dict) else {}
    top_provider = item.get("top_provider")
    top_provider = top_provider if isinstance(top_provider, dict) else {}

    return {
        "id": model_id,
        "name": item.get("name") if isinstance(item.get("name"), str) else model_id,
        "description": item.get("description") if isinstance(item.get("description"), str) else None,
        "context_length": item.get("context_length") if isinstance(item.get("context_length"), int) else None,
        "input_modalities": architecture.get("input_modalities") if isinstance(architecture.get("input_modalities"), list) else [],
        "output_modalities": architecture.get("output_modalities") if isinstance(architecture.get("output_modalities"), list) else [],
        "supported_parameters": item.get("supported_parameters") if isinstance(item.get("supported_parameters"), list) else [],
        "pricing": {
            "prompt_usd_per_million_tokens": _price_per_million(pricing.get("prompt")),
            "completion_usd_per_million_tokens": _price_per_million(pricing.get("completion")),
            "request_usd": _price_usd(pricing.get("request")),
            "image_usd": _price_usd(pricing.get("image")),
            "raw": {key: pricing.get(key) for key in ("prompt", "completion", "request", "image") if key in pricing},
        },
        "top_provider": {
            "context_length": top_provider.get("context_length"),
            "max_completion_tokens": top_provider.get("max_completion_tokens"),
            "is_moderated": top_provider.get("is_moderated"),
        },
    }


def list_models(*, base_url: str | None = None, timeout: int | None = None) -> list[dict[str, Any]]:
    """Fetch and normalize the current public OpenRouter model catalogue.

    No API key is read or required. This operation lists metadata only; it
    cannot create credentials, spend credits, or invoke a model.
    """
    base = (base_url or os.environ.get("ATLAS_OPENROUTER_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
    if not base.startswith(("https://", "http://")):
        raise ValueError("OpenRouter base URL must use HTTP or HTTPS")
    try:
        timeout_seconds = int(timeout if timeout is not None else os.environ.get("ATLAS_TIMEOUT", "30"))
    except (TypeError, ValueError) as exc:
        raise ValueError("timeout must be a positive integer") from exc
    if timeout_seconds < 1:
        raise ValueError("timeout must be a positive integer")

    request = urllib.request.Request(
        base + "/models",
        headers={"Accept": "application/json", "User-Agent": "The-Atlas model catalogue"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"OpenRouter model catalogue HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenRouter model catalogue connection failed: {exc.reason}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("OpenRouter model catalogue returned invalid JSON") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("OpenRouter model catalogue response must contain a data array")
    return [normalize_model(item) for item in payload["data"] if isinstance(item, dict)]


def filter_models(models: list[dict[str, Any]], query: str | None = None,
                  limit: int | None = None) -> list[dict[str, Any]]:
    """Filter catalogue entries by ID/name/description and apply a safe limit."""
    if limit is not None and limit < 1:
        raise ValueError("limit must be a positive integer")
    needle = (query or "").strip().casefold()
    selected = [
        model for model in models
        if not needle or needle in " ".join(
            str(model.get(field) or "") for field in ("id", "name", "description")
        ).casefold()
    ]
    selected.sort(key=lambda model: (str(model.get("name", "")).casefold(), model["id"]))
    return selected[:limit] if limit is not None else selected


def main() -> None:
    parser = argparse.ArgumentParser(
        description="List OpenRouter models and catalogue pricing (no API key or inference required)"
    )
    parser.add_argument("--search", help="case-insensitive search across model ID, name, and description")
    parser.add_argument("--limit", type=int, help="maximum number of models to display")
    parser.add_argument("--json", action="store_true", help="emit normalized JSON")
    args = parser.parse_args()

    models = filter_models(list_models(), args.search, args.limit)
    if args.json:
        print(json.dumps(models, indent=2, sort_keys=True))
        return
    print(f"{'MODEL ID':48} {'CONTEXT':>10} {'INPUT USD/1M':>14} {'OUTPUT USD/1M':>15}")
    for model in models:
        pricing = model["pricing"]
        context = model["context_length"]
        prompt = pricing["prompt_usd_per_million_tokens"]
        completion = pricing["completion_usd_per_million_tokens"]
        fmt = lambda value: "variable/unknown" if value is None else f"{value:.6g}"
        print(f"{model['id'][:48]:48} {str(context or '—'):>10} {fmt(prompt):>14} {fmt(completion):>15}")
    print(f"\n{len(models)} model(s). Prices are catalogue metadata, not a quote for a specific routed request.")


if __name__ == "__main__":
    main()
