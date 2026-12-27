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
