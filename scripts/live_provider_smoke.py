#!/usr/bin/env python3
"""Bounded, real API connectivity checks for configured model IDs.

One request per selected model; no retries. Raw provider response bodies are
preserved, while credentials and authorization headers are never recorded.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

PROMPT = (
    "Reply with exactly the word READY. This is a connectivity check, "
    "not a capability evaluation."
)
MAX_BUDGET_USD = 100.0
MAX_MODELS = 20
MAX_INPUT_TOKENS = 2000
MAX_OUTPUT_TOKENS = 128
TIMEOUT_SECONDS = 60

def fail(message: str) -> None:
    raise SystemExit(message)

def canonical_hash(value) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def load_json_env(name: str, default):
    try:
        return json.loads(os.environ.get(name, "") or json.dumps(default))
    except json.JSONDecodeError as exc:
        fail(f"{name} must contain valid JSON: {exc}")

def validate_config(models, prices, budget):
    if not isinstance(models, dict) or set(models) - {"openai", "anthropic", "google"}:
        fail("models_json must be an object with only openai, anthropic, google keys")
    selected = []
    for provider in ("openai", "anthropic", "google"):
        ids = models.get(provider, [])
        if not isinstance(ids, list) or any(not isinstance(x, str) or not x.strip() for x in ids):
            fail(f"{provider} model list must contain non-empty strings")
        if len(ids) != len(set(ids)):
            fail(f"duplicate model ID in {provider}")
        for model in ids:
            selected.append((provider, model))
    if not selected:
        fail("Select at least one model ID in models_json")
    if len(selected) > MAX_MODELS:
        fail(f"At most {MAX_MODELS} models may be selected in one run")
    if not isinstance(prices, dict):
        fail("prices_json must be an object")
    for provider, model in selected:
        entry = prices.get(provider, {}).get(model) if isinstance(prices.get(provider), dict) else None
        if not isinstance(entry, dict):
            fail(f"Missing price entry for {provider}/{model}")
        for key in ("input_per_million", "output_per_million"):
            value = entry.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                fail(f"Price {provider}/{model}/{key} must be a non-negative number")
    if not isinstance(budget, (int, float)) or budget <= 0 or budget > MAX_BUDGET_USD:
        fail(f"budget_usd must be greater than 0 and no more than {MAX_BUDGET_USD}")
    # Fail closed using conservative per-call token ceilings, not expected usage.
    worst_case = 0.0
    for provider, model in selected:
        p = prices[provider][model]
        worst_case += (MAX_INPUT_TOKENS * p["input_per_million"] +
                       MAX_OUTPUT_TOKENS * p["output_per_million"]) / 1_000_000
    if worst_case > budget:
        fail(f"Preflight upper-bound estimate ${worst_case:.6f} exceeds budget ${budget:.2f}")
    return selected, round(worst_case, 8)

def post_json(url, headers, body):
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers=headers, method="POST")
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read().decode("utf-8", errors="replace")
            status = response.status
            request_id = (response.headers.get("request-id") or
                          response.headers.get("x-request-id") or
                          response.headers.get("anthropic-request-id"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        status = exc.code
        request_id = (exc.headers.get("request-id") or
                      exc.headers.get("x-request-id") or
                      exc.headers.get("anthropic-request-id"))
    except Exception as exc:
        return None, None, None, int((time.perf_counter()-started)*1000), f"{type(exc).__name__}: {exc}"
    latency = int((time.perf_counter()-started)*1000)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = None
    error = None if 200 <= status < 300 else f"HTTP {status}"
    return raw, parsed, request_id, latency, error

def call_model(provider, model):
    if provider == "openai":
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key: return {"error": "OPENAI_API_KEY secret is not configured"}
        raw, data, rid, latency, error = post_json(
            "https://api.openai.com/v1/chat/completions",
            {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            {"model": model, "messages": [{"role": "user", "content": PROMPT}],
             "max_tokens": MAX_OUTPUT_TOKENS, "temperature": 0},
        )
        usage = (data or {}).get("usage")
        text = (((data or {}).get("choices") or [{}])[0].get("message") or {}).get("content")
        returned = (data or {}).get("model")
    elif provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not key: return {"error": "ANTHROPIC_API_KEY secret is not configured"}
        raw, data, rid, latency, error = post_json(
            "https://api.anthropic.com/v1/messages",
            {"x-api-key": key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
            {"model": model, "max_tokens": MAX_OUTPUT_TOKENS,
             "messages": [{"role": "user", "content": PROMPT}]},
        )
        usage = (data or {}).get("usage")
        blocks = (data or {}).get("content") or []
        text = "\n".join(x.get("text", "") for x in blocks if isinstance(x, dict))
        returned = (data or {}).get("model")
    else:
        key = os.environ.get("GOOGLE_API_KEY", "")
        if not key: return {"error": "GOOGLE_API_KEY secret is not configured"}
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent?key=" + key
        raw, data, rid, latency, error = post_json(
            url, {"Content-Type": "application/json"},
            {"contents": [{"parts": [{"text": PROMPT}]}],
             "generationConfig": {"maxOutputTokens": MAX_OUTPUT_TOKENS, "temperature": 0}},
        )
        usage = (data or {}).get("usageMetadata")
        candidates = (data or {}).get("candidates") or []
        parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
        text = "\n".join(x.get("text", "") for x in parts if isinstance(x, dict))
        returned = model
    if raw is None:
        return {"error": error, "latency_ms": latency}
    return {
        "http_status": 200 if not error else int(error.split()[1]) if error.startswith("HTTP ") else None,
        "provider": provider, "requested_model": model, "returned_model": returned,
        "provider_request_id": rid, "latency_ms": latency,
        "request_body": {"model": model, "prompt": PROMPT, "max_output_tokens": MAX_OUTPUT_TOKENS},
        "raw_response": raw, "response_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "response_text": text, "usage": usage, "error": error,
    }

def token_counts(provider, usage):
    if not isinstance(usage, dict): return None, None
    if provider == "openai":
        return usage.get("prompt_tokens"), usage.get("completion_tokens")
    if provider == "anthropic":
        return usage.get("input_tokens"), usage.get("output_tokens")
    return usage.get("promptTokenCount"), usage.get("candidatesTokenCount")

def main():
    models = load_json_env("ATLAS_MODELS_JSON", {})
    prices = load_json_env("ATLAS_PRICES_JSON", {})
    try: budget = float(os.environ.get("ATLAS_BUDGET_USD", "100"))
    except ValueError: fail("ATLAS_BUDGET_USD must be numeric")
    selected, worst_case = validate_config(models, prices, budget)
    for provider, _ in selected:
        secret = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY",
                  "google": "GOOGLE_API_KEY"}[provider]
        if not os.environ.get(secret):
            fail(f"Selected {provider} models require the GitHub Actions secret {secret}")
    results = []
    actual_total = 0.0
    for provider, model in selected:
        print(f"Calling {provider}/{model}", flush=True)
        result = call_model(provider, model)
        if result.get("error") and not result.get("raw_response"):
            result.update({"provider": provider, "requested_model": model})
        inp, out = token_counts(provider, result.get("usage"))
        result["input_tokens"] = inp
        result["output_tokens"] = out
        price = prices[provider][model]
        if isinstance(inp, int) and isinstance(out, int):
            result["estimated_cost_usd"] = round(
                (inp*price["input_per_million"] + out*price["output_per_million"])/1_000_000, 8)
            actual_total += result["estimated_cost_usd"]
        else:
            result["estimated_cost_usd"] = None
        results.append(result)
        if actual_total > budget:
            fail(f"Recorded usage estimate exceeded budget ceiling ${budget:.2f}; stopping")
    payload = {
        "study_type": "live_provider_connectivity_smoke_test",
        "not_a_comparative_evaluation": True,
        "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "prompt": PROMPT, "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest(),
        "models_config_sha256": canonical_hash(models),
        "prices_config_sha256": canonical_hash(prices),
        "budget_ceiling_usd": budget, "preflight_worst_case_usd": worst_case,
        "estimated_actual_cost_usd": round(actual_total, 8),
        "limits": {"max_input_tokens_for_preflight": MAX_INPUT_TOKENS,
                   "max_output_tokens_per_call": MAX_OUTPUT_TOKENS,
                   "automatic_retries": 0, "max_models": MAX_MODELS},
        "results": results,
        "interpretation": "Connectivity and provider metadata only. This does not measure model capability or intervention effects.",
    }
    out = Path("atlas-live-smoke-results.json")
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"models_called": len(results), "estimated_cost_usd": actual_total,
                      "result_file": str(out)}, indent=2))
    if any(x.get("error") for x in results):
        fail("One or more provider calls failed; raw results were written for audit")

if __name__ == "__main__":
    main()
