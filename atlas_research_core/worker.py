"""Leased research worker: claim -> invoke -> preserve artifacts -> submit.

The worker executes only a declared prompt against a configured provider. It
does not execute arbitrary Python from experiment specifications, invent
hypotheses, or evaluate its own result.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import os
import socket
from .database import connect_database
import time
from typing import Any

from .artifact_store import ArtifactStore, artifact_store_from_env
from .lease import LeaseHeartbeat, LeaseLostError
from .providers import ModelProvider, provider_from_env
from .billing import validate_cost_evidence
from .research_controller import ResearchController
from .research_commons import ResearchCommons
from .research_contributions import (
    build_execution_contribution, publish_pending_contributions, verify_artifacts,
)


def _index_artifact(controller: ResearchController, metadata: dict[str, str], worker_id: str) -> None:
    """Make worker-written objects discoverable through the authenticated API."""
    db = connect_database(controller.db_path, timeout=30)
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS artifacts(
            sha256 TEXT PRIMARY KEY, uri TEXT NOT NULL, content_type TEXT NOT NULL,
            size INTEGER NOT NULL, created_by TEXT NOT NULL, created_at REAL NOT NULL)""")
        db.execute(
            "INSERT OR IGNORE INTO artifacts VALUES(?,?,?,?,?,?)",
            (metadata["sha256"], metadata["uri"], metadata["content_type"],
             int(metadata["size"]), worker_id, time.time()),
        )
        db.commit()
    finally:
        db.close()


def run_once(controller: ResearchController, provider: ModelProvider,
             artifacts: ArtifactStore, worker_id: str,
             *, lease_seconds: int = 300) -> dict[str, Any] | None:
    commons = ResearchCommons(controller.db_path)
    publish_pending_contributions(controller, commons)
    experiment = controller.claim(worker_id, lease_seconds=lease_seconds)
    if experiment is None:
        return None

    with LeaseHeartbeat(
        lambda: controller.heartbeat(experiment["id"], worker_id, lease_seconds=lease_seconds),
        lease_seconds,
    ) as lease:
        spec = experiment["spec"]
        prompt = spec.get("prompt")
        request_bytes = json.dumps({
            "experiment_id": experiment["id"],
            "objective_id": experiment["objective_id"],
            "iteration": experiment["iteration"],
            "spec": spec,
            "provider": provider.name,
            "spend_reservation": experiment.get("spend_reservation"),
            "request_policy": spec.get("settings", {}),
            "provider_attempt": experiment.get("provider_attempt"),
        }, sort_keys=True, ensure_ascii=False).encode("utf-8")
        lease.check()
        request_artifact = lease.run(lambda: artifacts.put(request_bytes, content_type="application/json"))
        _index_artifact(controller, request_artifact, worker_id)
    
        started = time.time()
        try:
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("experiment spec must contain a non-empty 'prompt' string")
            attempt = experiment["provider_attempt"]
            provider_settings = dict(spec.get("settings") or {})
            if provider.name == "openrouter":
                provider_settings["_atlas_execution"] = {"attempt_id": attempt["attempt_id"]}
            # Persist the attempt and request fingerprint before crossing the provider boundary.
            dispatch = controller.mark_dispatched(
                experiment["id"], worker_id, attempt_id=attempt["attempt_id"],
                provider=provider.name, request_fingerprint=hashlib.sha256(request_bytes).hexdigest(),
            )
            response = lease.run(lambda: provider.generate(prompt, provider_settings))
            outcome = "completed"
            error = None
        except LeaseLostError:
            raise
        except Exception as exc:  # preserve execution failures as evidence, not silent retries
            response = {}
            outcome = "execution_error"
            error = {"type": type(exc).__name__, "message": str(exc)[:2000]}
    
        billing_reconciliation = None
        reservation = experiment.get("spend_reservation")
        if reservation is not None:
            try:
                reconciler = getattr(provider, "reconcile_cost", None)
                if not callable(reconciler):
                    raise ValueError(f"provider {provider.name!r} does not expose authoritative cost reconciliation")
                evidence = validate_cost_evidence(
                    reconciler(response, experiment["provider_attempt"]),
                    provider=provider.name,
                    attempt=experiment["provider_attempt"],
                    expected_request_id=(response.get("request_id") if isinstance(response, dict) else None),
                )
                settled = controller.spend_budget.settle(
                    experiment["id"], evidence["cost_usd"],
                    cost_source=evidence["cost_source"],
                    authoritative=True,
                    request_id=evidence.get("request_id"),
                )
                billing_reconciliation = {
                    "status": "settled",
                    "source": evidence["cost_source"],
                    "evidence": evidence,
                    "reservation": settled,
                }
            except Exception as reconciliation_error:
                unknown = controller.spend_budget.mark_unknown(
                    experiment["id"],
                    request_id=(response.get("request_id") if isinstance(response, dict) else None),
                )
                billing_reconciliation = {
                    "status": "unknown",
                    "error": str(reconciliation_error)[:1000],
                    "reservation": unknown,
                }

        final_reservation = (
            controller.spend_budget.reservation(experiment["id"])
            if reservation is not None else None
        )
        result_payload = {
            "schema_version": "atlas.experiment-result.v1",
            "experiment_id": experiment["id"],
            "objective_id": experiment["objective_id"],
            "iteration": experiment["iteration"],
            "execution_status": outcome,
            "provider": provider.name,
            "started_at_unix": started,
            "finished_at_unix": time.time(),
            "duration_seconds": round(time.time() - started, 6),
            "response": response,
            "error": error,
            "request_artifact": request_artifact["sha256"],
            "provider_attempt": {
                **experiment["provider_attempt"],
                "provider": provider.name,
                "status": "dispatched",
                "request_fingerprint": hashlib.sha256(request_bytes).hexdigest(),
                "dispatched_at": (
                    dispatch.get("provider_attempt", dispatch).get("dispatched_at")
                    if isinstance(dispatch, dict) else None
                ),
            },
            "spend_reservation": final_reservation,
            "billing_reconciliation": billing_reconciliation,
            "provider_provenance": ({
                "provider": response.get("provider", provider.name),
                "requested_model": response.get("requested_model"),
                "returned_model": response.get("model"),
                "request_id": response.get("request_id"),
                "generation_id": response.get("generation_id"),
                "usage": response.get("usage"),
                "request_policy": response.get("request_policy"),
                "provider_routing": response.get("provider_routing"),
            } if isinstance(response, dict) else None),
        }
        encoded = json.dumps(result_payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        lease.check()
        result_artifact = lease.run(lambda: artifacts.put(encoded, content_type="application/json"))
        _index_artifact(controller, result_artifact, worker_id)
        result_payload["artifact_refs"] = [request_artifact["sha256"], result_artifact["sha256"]]
        verify_artifacts(artifacts, result_payload)
        experiment_context = controller.get_experiment(experiment["id"])
        contribution = build_execution_contribution(commons, experiment_context, worker_id, result_payload)
        lease.check()
        controller.submit_result(experiment["id"], worker_id, result_payload, contribution=contribution)
        publication = publish_pending_contributions(controller, commons)
        return {
            "experiment_id": experiment["id"],
            "execution_status": outcome,
            "artifact_refs": result_payload["artifact_refs"],
            "research_record_id": contribution["record_id"],
            "contribution_status": controller.contribution_status(experiment["id"]),
            "publication_error": publication["failed"][0]["error"] if publication["failed"] else None,
            "submitted": True,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Atlas research experiments from the shared coordinator")
    parser.add_argument("--db", default=os.getenv("ATLAS_METADATA_DB", "atlas-platform.sqlite"))
    parser.add_argument("--worker-id", default=os.getenv("ATLAS_WORKER_ID", socket.gethostname()))
    parser.add_argument("--provider", default=os.getenv("ATLAS_PROVIDER", "openai-compatible"))
    parser.add_argument("--lease-seconds", type=int, default=300)
    parser.add_argument("--poll-seconds", type=float, default=5)
    parser.add_argument("--max-jobs", type=int, default=1,
                        help="maximum experiments to claim in this process; 0 means poll indefinitely")
    args = parser.parse_args()
    if args.max_jobs < 0 or args.poll_seconds <= 0:
        parser.error("--max-jobs must be >= 0 and --poll-seconds must be positive")

    controller = ResearchController(args.db)
    provider = provider_from_env(args.provider)
    artifacts = artifact_store_from_env()
    completed = 0
    while args.max_jobs == 0 or completed < args.max_jobs:
        result = run_once(controller, provider, artifacts, args.worker_id,
                          lease_seconds=args.lease_seconds)
        if result is None:
            if args.max_jobs != 0:
                break
            time.sleep(args.poll_seconds)
            continue
        print(json.dumps(result, sort_keys=True))
        completed += 1


if __name__ == "__main__":
    main()
