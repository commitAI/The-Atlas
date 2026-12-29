import json
import math
import os
import urllib.request
import urllib.error

def resolve_inference_settings(temperature=None):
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
    try:
        timeout_seconds = int(os.environ.get("ATLAS_TIMEOUT", "90"))
    except ValueError as exc:
        raise ValueError("ATLAS_TIMEOUT must be a positive integer") from exc
    if timeout_seconds < 1:
        raise ValueError("ATLAS_TIMEOUT must be a positive integer")
    return {
        "temperature": resolved_temperature,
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
    for key_name in ("allow_fallbacks", "require_parameters", "zdr"):
        if key_name in routing and not isinstance(routing[key_name], bool):
            raise ValueError(f"OpenRouter routing {key_name} must be a boolean")
    if "data_collection" in routing and routing["data_collection"] not in {"allow", "deny"}:
        raise ValueError("OpenRouter data_collection must be 'allow' or 'deny'")

    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": settings["temperature"],
        "response_format": settings["response_format"],
        "provider": routing,
    }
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
    return parsed
