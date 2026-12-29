import json
import math
import os
import urllib.request
import urllib.error
from urllib.parse import urlencode
from decimal import Decimal, InvalidOperation
import re
import re

def resolve_inference_settings(temperature=None, max_tokens=None, max_price=None):
    """Resolve and validate request settings once for recording and execution."""
    raw_temperature = (
        temperature if temperature is not None
        else os.environ.get("ATLAS_TEMPERATURE", "0")
    )
    try:
        resolved_temperature = float(raw_temperature)
    except (TypeError, ValueError) as exc:
        raise ValueError("temperature must be a number between 0 and 2") from exc
    if not math.isfinite(resolved_temperature) or not 0 <= resolved_temperature <= 2:
        raise ValueError("temperature must be a finite number between 0 and 2")
    if max_tokens is not None and (not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or max_tokens < 1):
        raise ValueError("max_tokens must be a positive integer")
    if max_price is not None:
        if not isinstance(max_price, dict) or not max_price:
            raise ValueError("max_price must be a non-empty object")
        allowed_prices = {"prompt", "completion", "request", "image"}
        if set(max_price) - allowed_prices:
            raise ValueError("max_price supports only prompt, completion, request, and image")
        normalized_prices = {}
        for field, value in max_price.items():
            if isinstance(value, bool):
                raise ValueError("max_price values must be finite non-negative numbers")
            try:
                price = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError("max_price values must be finite non-negative numbers") from exc
            if not math.isfinite(price) or price < 0:
                raise ValueError("max_price values must be finite non-negative numbers")
            normalized_prices[field] = price
        max_price = normalized_prices
    try:
        timeout_seconds = int(os.environ.get("ATLAS_TIMEOUT", "90"))
    except ValueError as exc:
        raise ValueError("ATLAS_TIMEOUT must be a positive integer") from exc
    if timeout_seconds < 1:
        raise ValueError("ATLAS_TIMEOUT must be a positive integer")
    return {
        "temperature": resolved_temperature,
        "max_tokens": max_tokens,
        "max_price": max_price,
        "response_format": {"type": "json_object"},
        "timeout_seconds": timeout_seconds,
    }

def demo(prompt, settings=None):
    return {
        "verdict": "unknown",
        "explanation": "SYNTHETIC PLACEHOLDER: no model inference was performed.",
        "model": "demo",
        "provider": "synthetic",
    }

def openai_compatible(prompt, settings=None):
    base = os.environ.get("ATLAS_OPENAI_BASE_URL", "").rstrip("/")
    model = os.environ.get("ATLAS_OPENAI_MODEL", "")
    key = os.environ.get("ATLAS_OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
    if not base or not model:
        raise RuntimeError("Set ATLAS_OPENAI_BASE_URL and ATLAS_OPENAI_MODEL")
    settings = settings or resolve_inference_settings()
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": settings["temperature"],
        "response_format": settings["response_format"],
    }
    if settings.get("max_tokens") is not None:
        body["max_tokens"] = settings["max_tokens"]
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    request = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=settings["timeout_seconds"]) as result:
            payload = json.loads(result.read().decode("utf-8"))
            request_id = result.headers.get("x-request-id")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"endpoint HTTP {exc.code}: {detail}") from exc
    message = payload["choices"][0]["message"]["content"]
    parsed = json.loads(message)
    if not isinstance(parsed, dict):
        raise ValueError("model content was not a JSON object")
    parsed["usage"] = payload.get("usage")
    parsed["model"] = payload.get("model", model)
    parsed["request_id"] = request_id or payload.get("id")
    parsed["finish_reason"] = payload["choices"][0].get("finish_reason")
    return parsed


def openrouter(prompt, settings=None):
    """Run one structured inference through OpenRouter's Chat Completions API.

    Routing preferences are configured as JSON in
    ATLAS_OPENROUTER_PROVIDER_ROUTING. By default provider fallbacks are
    disabled so a research run cannot silently move to another endpoint.
    """
    base = os.environ.get(
        "ATLAS_OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    ).rstrip("/")
    model = os.environ.get("ATLAS_OPENROUTER_MODEL", "").strip()
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set OPENROUTER_API_KEY for the OpenRouter provider")
    if not model:
        raise RuntimeError("Set ATLAS_OPENROUTER_MODEL for the OpenRouter provider")

    settings = settings or resolve_inference_settings()
    raw_routing = os.environ.get("ATLAS_OPENROUTER_PROVIDER_ROUTING", "")
    if raw_routing:
        try:
            routing = json.loads(raw_routing)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "ATLAS_OPENROUTER_PROVIDER_ROUTING must be a JSON object"
            ) from exc
        if not isinstance(routing, dict):
            raise ValueError("ATLAS_OPENROUTER_PROVIDER_ROUTING must be a JSON object")
    else:
        routing = {"allow_fallbacks": False, "require_parameters": True}

    allowed_routing_keys = {
        "order", "only", "ignore", "allow_fallbacks", "require_parameters",
        "data_collection", "zdr", "sort", "max_price", "quantizations",
    }
    unsupported = set(routing) - allowed_routing_keys
    if unsupported:
        raise ValueError(
            "unsupported OpenRouter routing settings: "
            + ", ".join(sorted(unsupported))
        )
    for key_name in ("order", "only", "ignore", "quantizations"):
        if key_name in routing and (
            not isinstance(routing[key_name], list)
            or not all(isinstance(item, str) and item for item in routing[key_name])
        ):
            raise ValueError(f"OpenRouter routing {key_name} must be a list of strings")
    if "max_price" in routing:
        if not isinstance(routing["max_price"], dict):
            raise ValueError("OpenRouter routing max_price must be an object")
        routing["max_price"] = resolve_inference_settings(
            max_price=routing["max_price"]
        )["max_price"]
    for key_name in ("allow_fallbacks", "require_parameters", "zdr"):
        if key_name in routing and not isinstance(routing[key_name], bool):
            raise ValueError(f"OpenRouter routing {key_name} must be a boolean")
    if "data_collection" in routing and routing["data_collection"] not in {"allow", "deny"}:
        raise ValueError("OpenRouter data_collection must be 'allow' or 'deny'")

    # Request ceilings tighten, but never weaken, environment-level ceilings.
    if settings.get("max_price") is not None:
        configured = routing.get("max_price", {})
        if not isinstance(configured, dict):
            raise ValueError("OpenRouter routing max_price must be an object")
        effective = {}
        for field in set(settings["max_price"]) | set(configured):
            request_limit = settings["max_price"].get(field)
            environment_limit = configured.get(field)
            if request_limit is not None and environment_limit is not None:
                effective[field] = min(request_limit, environment_limit)
            else:
                effective[field] = request_limit if request_limit is not None else environment_limit
        routing["max_price"] = effective
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": settings["temperature"],
        "response_format": settings["response_format"],
        "provider": routing,
    }
    execution_context = settings.get("atlas_execution")
    if execution_context is not None:
        if not isinstance(execution_context, dict):
            raise ValueError("atlas_execution must be an object")
        attempt_id = execution_context.get("attempt_id")
        if not isinstance(attempt_id, str) or not re.fullmatch(r"[0-9a-f]{32}", attempt_id):
            raise ValueError("atlas_execution requires a valid attempt_id")
        # OpenRouter persists this only when workspace request-metadata logging is enabled.
        body["metadata"] = {"atlas_attempt_id": attempt_id}
    if settings.get("max_tokens") is not None:
        body["max_tokens"] = settings["max_tokens"]
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + key,
    }
    referer = os.environ.get("OPENROUTER_HTTP_REFERER")
    title = os.environ.get("OPENROUTER_APP_TITLE", "The Atlas")
    if referer:
        headers["HTTP-Referer"] = referer
    if title:
        headers["X-OpenRouter-Title"] = title

    request = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=settings["timeout_seconds"]) as result:
            payload = json.loads(result.read().decode("utf-8"))
            request_header_id = result.headers.get("x-request-id")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"OpenRouter HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenRouter connection failed: {exc.reason}") from exc

    try:
        choice = payload["choices"][0]
        message = choice["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("OpenRouter returned an incomplete chat completion") from exc
    if not isinstance(message, str):
        raise ValueError("OpenRouter returned non-text content; Atlas requires JSON text")
    try:
        parsed = json.loads(message)
    except json.JSONDecodeError as exc:
        raise ValueError("OpenRouter model content was not valid JSON") from exc
    if not isinstance(parsed, dict):
        raise ValueError("OpenRouter model content was not a JSON object")

    parsed["provider"] = "openrouter"
    parsed["model"] = payload.get("model", model)
    parsed["requested_model"] = model
    parsed["request_id"] = request_header_id or payload.get("id")
    parsed["generation_id"] = payload.get("id")
    parsed["finish_reason"] = choice.get("finish_reason")
    parsed["usage"] = payload.get("usage")
    parsed["provider_routing"] = routing
    parsed["request_policy"] = {
        "max_tokens": settings.get("max_tokens"),
        "max_price": routing.get("max_price"),
    }
    return parsed


def openrouter_generation_metadata(generation_id: str) -> dict:
    """Fetch provider-side generation metadata for authoritative cost reconciliation."""
    if not isinstance(generation_id, str) or not re.fullmatch(
        r"gen-[0-9A-Za-z-]{1,123}", generation_id
    ):
        raise ValueError("a valid OpenRouter generation ID is required")
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY is required for generation reconciliation")
    base = os.environ.get(
        "ATLAS_OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    ).rstrip("/")
    url = base + "/generation?" + urlencode({"id": generation_id})
    request = urllib.request.Request(
        url, headers={"Authorization": "Bearer " + key, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as result:
            payload = json.loads(result.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:500]
        raise RuntimeError(f"OpenRouter generation lookup HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"OpenRouter generation lookup failed: {exc.reason}") from exc
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, dict) or data.get("id") != generation_id:
        raise ValueError("OpenRouter generation lookup returned mismatched or incomplete metadata")
    raw_cost = data.get("total_cost")
    if isinstance(raw_cost, bool) or raw_cost is None:
        raise ValueError("OpenRouter generation metadata has no authoritative total_cost")
    try:
        cost = Decimal(str(raw_cost))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("OpenRouter generation total_cost is malformed") from exc
    if not cost.is_finite() or cost < 0:
        raise ValueError("OpenRouter generation total_cost must be finite and non-negative")
    data["total_cost"] = format(cost, "f")
    return data


def openrouter_reconcile_cost(
    provenance: dict | None, attempt: dict, operator_reference: str | None = None,
) -> dict:
    """Return normalized authoritative cost evidence for the provider contract."""
    provenance = provenance if isinstance(provenance, dict) else {}
    generation_id = operator_reference or provenance.get("generation_id")
    if not isinstance(generation_id, str) or not generation_id:
        raise ValueError("OpenRouter generation ID is required for cost reconciliation")
    generation = openrouter_generation_metadata(generation_id)
    metadata = generation.get("metadata")
    saved_attempt_id = metadata.get("atlas_attempt_id") if isinstance(metadata, dict) else None
    if operator_reference is not None and saved_attempt_id != attempt.get("attempt_id"):
        raise ValueError(
            "operator-supplied generation ID requires matching saved Atlas attempt metadata"
        )
    if saved_attempt_id is not None and saved_attempt_id != attempt.get("attempt_id"):
        raise ValueError("OpenRouter generation metadata does not match the Atlas attempt")
    expected_request_id = provenance.get("request_id")
    if expected_request_id and generation.get("request_id") != expected_request_id:
        raise ValueError("OpenRouter request ID does not match saved request provenance")
    return {
        "provider": "openrouter",
        "authoritative": True,
        "cost_usd": generation["total_cost"],
        "cost_source": "openrouter_generation_api.total_cost",
        "provider_reference": generation_id,
        "request_id": generation.get("request_id"),
        "attempt_id": saved_attempt_id,
    }
