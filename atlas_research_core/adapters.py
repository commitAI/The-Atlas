import json
import os
import urllib.request
import urllib.error

def demo(prompt):
    return {
        "verdict": "unknown",
        "explanation": "SYNTHETIC PLACEHOLDER: no model inference was performed.",
        "model": "demo",
        "provider": "synthetic",
    }

def openai_compatible(prompt):
    base = os.environ.get("ATLAS_OPENAI_BASE_URL", "").rstrip("/")
    model = os.environ.get("ATLAS_OPENAI_MODEL", "")
    key = os.environ.get("ATLAS_OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
    if not base or not model:
        raise RuntimeError("Set ATLAS_OPENAI_BASE_URL and ATLAS_OPENAI_MODEL")
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": float(os.environ.get("ATLAS_TEMPERATURE", "0")),
        "response_format": {"type": "json_object"},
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
        with urllib.request.urlopen(request, timeout=int(os.environ.get("ATLAS_TIMEOUT", "90"))) as result:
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
