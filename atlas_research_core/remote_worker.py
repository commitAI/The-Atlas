"""HTTP-connected Atlas worker for execution on a separate machine.

The worker keeps no copy of coordinator metadata. It claims and submits through
the authenticated API and uploads immutable artifacts to the API's artifact
store. Configure ATLAS_API_URL, ATLAS_AGENT_ID, and ATLAS_AGENT_TOKEN.
"""
from __future__ import annotations

import argparse
import base64
import json
import hashlib
import os
import socket
import threading
import time
import urllib.error
import urllib.request
from typing import Any

from .providers import ModelProvider, provider_from_env
from .lease import LeaseHeartbeat, LeaseLostError

MAX_ARTIFACT_BYTES = 5 * 1024 * 1024


class AtlasHTTPClient:
    def __init__(self, base_url: str, agent_id: str, token: str, *, timeout: float = 30):
        if not base_url.startswith(("https://", "http://")):
            raise ValueError("API URL must use http:// or https://")
        if not agent_id or len(agent_id) > 128:
            raise ValueError("agent ID must be 1-128 characters")
        if not token or len(token) < 16:
            raise ValueError("agent token must contain at least 16 characters")
        self.base_url = base_url.rstrip("/")
        self.agent_id = agent_id
        self.token = token
        self.timeout = timeout

    def request(self, method: str, path: str, payload: dict | None = None) -> Any:
        data = None if payload is None else json.dumps(payload, sort_keys=True).encode()
        request = urllib.request.Request(
            self.base_url + path, data=data, method=method,
            headers={
                "Authorization": "Bearer " + self.token,
                "X-Atlas-Agent": self.agent_id,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            try:
                message = json.loads(detail).get("error", detail)
            except (json.JSONDecodeError, AttributeError):
                message = detail
            raise RuntimeError(f"Atlas API returned HTTP {exc.code}: {message}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"could not reach Atlas API: {exc.reason}") from exc
        return json.loads(raw) if raw else None

    def claim(self, lease_seconds: int) -> dict | None:
        response = self.request("POST", "/v1/research/claim", {"lease_seconds": lease_seconds})
        return response.get("experiment")

    def heartbeat(self, experiment_id: str, lease_seconds: int) -> None:
        self.request("POST", f"/v1/research/experiments/{experiment_id}/heartbeat",
                     {"lease_seconds": lease_seconds})

    def dispatch(self, experiment_id: str, *, attempt_id: str,
                 provider: str, request_fingerprint: str) -> dict:
        """Durably mark the provider boundary before a remote worker sends inference."""
        return self.request("POST", f"/v1/research/experiments/{experiment_id}/dispatch", {
            "attempt_id": attempt_id,
            "provider": provider,
            "request_fingerprint": request_fingerprint,
        })

    def put_artifact(self, data: bytes, content_type: str = "application/json") -> dict:
        if len(data) > MAX_ARTIFACT_BYTES:
            raise ValueError(f"artifact exceeds remote worker limit of {MAX_ARTIFACT_BYTES} bytes")
        return self.request("POST", "/v1/artifacts", {
            "data_base64": base64.b64encode(data).decode("ascii"),
            "content_type": content_type,
        })

    def submit_result(self, experiment_id: str, result: dict) -> None:
        self.request("POST", f"/v1/research/experiments/{experiment_id}/results",
                     {"result": result})


def run_once(client: AtlasHTTPClient, provider: ModelProvider, worker_id: str,
             *, lease_seconds: int = 300) -> dict | None:
    experiment = client.claim(lease_seconds)
    if experiment is None:
        return None

    started = time.time()
    with LeaseHeartbeat(
        lambda: client.heartbeat(experiment["id"], lease_seconds), lease_seconds,
    ) as lease:
        spec = experiment["spec"]
        request_payload = {
            "experiment_id": experiment["id"],
            "objective_id": experiment["objective_id"],
            "iteration": experiment["iteration"],
            "spec": spec,
            "provider": provider.name,
            "worker_id": worker_id,
            "provider_attempt": experiment.get("provider_attempt"),
        }
        request_data = json.dumps(request_payload, sort_keys=True, ensure_ascii=False).encode()
        lease.check()
        request_meta = lease.run(lambda: client.put_artifact(request_data))
        dispatch = None
        try:
            prompt = spec.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("experiment spec must contain a non-empty 'prompt' string")
            # The coordinator must durably record the potentially billable boundary
            # before this remote process is allowed to contact its model provider.
            attempt = experiment["provider_attempt"]
            provider_settings = dict(spec.get("settings") or {})
            if provider.name == "openrouter":
                provider_settings["_atlas_execution"] = {"attempt_id": attempt["attempt_id"]}
            request_fingerprint = hashlib.sha256(request_data).hexdigest()
            dispatch = lease.run(lambda: client.dispatch(
                experiment["id"], attempt_id=attempt["attempt_id"],
                provider=provider.name, request_fingerprint=request_fingerprint,
            ))
            response = lease.run(lambda: provider.generate(prompt, provider_settings))
            outcome, error = "completed", None
        except LeaseLostError:
            raise
        except Exception as exc:
            response = {}
            outcome = "execution_error"
            error = {"type": type(exc).__name__, "message": str(exc)[:2000]}

        finished = time.time()
        result = {
            "schema_version": "atlas.experiment-result.v1",
            "experiment_id": experiment["id"],
            "objective_id": experiment["objective_id"],
            "iteration": experiment["iteration"],
            "execution_status": outcome,
            "provider": provider.name,
            "worker_id": worker_id,
            "started_at_unix": started,
            "finished_at_unix": finished,
            "duration_seconds": round(finished - started, 6),
            "response": response,
            "error": error,
            "request_artifact": request_meta["sha256"],
            "dispatch": dispatch,
            "provider_attempt": {
                **experiment["provider_attempt"],
                "provider": provider.name,
                "status": "dispatched" if dispatch else "claimed",
                "request_fingerprint": request_fingerprint if "request_fingerprint" in locals() else None,
                "dispatched_at": (
                    dispatch.get("provider_attempt", {}).get("dispatched_at")
                    if isinstance(dispatch, dict) else None
                ),
            },
        }
        result_data = json.dumps(result, sort_keys=True, ensure_ascii=False).encode()
        lease.check()
        result_meta = lease.run(lambda: client.put_artifact(result_data))
        result["artifact_refs"] = [request_meta["sha256"], result_meta["sha256"]]
        lease.check()
        client.submit_result(experiment["id"], result)
    return {"experiment_id": experiment["id"], "execution_status": outcome,
            "artifact_refs": result["artifact_refs"], "submitted": True}

def main() -> None:
    parser = argparse.ArgumentParser(description="Execute Atlas experiments on a remote machine")
    parser.add_argument("--api-url", default=os.getenv("ATLAS_API_URL"))
    parser.add_argument("--agent-id", default=os.getenv("ATLAS_AGENT_ID", socket.gethostname()))
    parser.add_argument("--lease-seconds", type=int, default=300)
    parser.add_argument("--poll-seconds", type=float, default=5)
    parser.add_argument("--max-jobs", type=int, default=1,
                        help="maximum jobs; 0 polls indefinitely")
    parser.add_argument("--provider", default=os.getenv("ATLAS_PROVIDER", "openai-compatible"))
    args = parser.parse_args()
    token = os.getenv("ATLAS_AGENT_TOKEN", "")
    if not args.api_url:
        parser.error("--api-url or ATLAS_API_URL is required")
    if not token or len(token) < 16:
        parser.error("ATLAS_AGENT_TOKEN must contain at least 16 characters")
    if args.max_jobs < 0 or args.poll_seconds <= 0 or not 10 <= args.lease_seconds <= 86400:
        parser.error("invalid max-jobs, poll-seconds, or lease-seconds")
    client = AtlasHTTPClient(args.api_url, args.agent_id, token)
    provider = provider_from_env(args.provider)
    completed = 0
    while args.max_jobs == 0 or completed < args.max_jobs:
        result = run_once(client, provider, args.agent_id, lease_seconds=args.lease_seconds)
        if result is None:
            if args.max_jobs:
                break
            time.sleep(args.poll_seconds)
            continue
        print(json.dumps(result, sort_keys=True))
        completed += 1


if __name__ == "__main__":
    main()
