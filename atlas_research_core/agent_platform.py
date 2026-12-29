"""Remote, agent-operated research task API for The Atlas.

This is a small reference service, not a claim of production-grade multi-tenant
security. Put it behind HTTPS and an identity-aware gateway before public use.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import secrets
from .database import connect_database
import time
import uuid
from typing import Any
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .artifact_store import artifact_store_from_env
from .research_controller import ResearchController
from .adapters import openrouter_generation_metadata
from .research_commons import ResearchCommons
from .research_contributions import (
    build_execution_contribution, publish_pending_contributions as publish_outbox,
    verify_artifacts,
)

MAX_BODY = 8 * 1024 * 1024
TASK_ID = re.compile(r"^[0-9a-f]{32}$")


def connect(path: str):
    db = connect_database(path, timeout=30)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS tasks(
        id TEXT PRIMARY KEY, parent_task_id TEXT, title TEXT NOT NULL,
        objective TEXT NOT NULL, protocol_json TEXT NOT NULL,
        status TEXT NOT NULL, created_by TEXT NOT NULL,
        claimed_by TEXT, created_at REAL NOT NULL, claimed_at REAL,
        completed_at REAL, result_artifact TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS artifacts(
        sha256 TEXT PRIMARY KEY, uri TEXT NOT NULL, content_type TEXT NOT NULL,
        size INTEGER NOT NULL, created_by TEXT NOT NULL, created_at REAL NOT NULL)""")
    db.commit()
    return db


def task_dict(row):
    value = dict(row)
    value["protocol"] = json.loads(value.pop("protocol_json"))
    return value


class AgentAPI:
    """Configurable HTTP API; storage and task metadata backends can be replaced."""
    def __init__(self, db_path: str, token: str | dict[str, Any], artifact_store=None):
        if isinstance(token, dict):
            if not token:
                raise ValueError("agent credential map must not be empty")
            self.agent_tokens = {}
            self.agent_roles = {}
            allowed_roles = {"coordinator", "worker", "evaluator", "reader"}
            for identity, credential in token.items():
                if not isinstance(identity, str) or not identity.strip():
                    raise ValueError("agent identities must be non-empty strings")
                if isinstance(credential, str):
                    secret, roles = credential, None  # identity-bound compatibility mode
                elif isinstance(credential, dict):
                    secret, roles = credential.get("token"), credential.get("roles")
                    if not isinstance(roles, list) or not roles or not set(roles) <= allowed_roles:
                        raise ValueError(f"credential for {identity!r} must declare non-empty roles from {sorted(allowed_roles)}")
                    self.agent_roles[identity] = set(roles)
                else:
                    raise ValueError(f"credential for {identity!r} must be a secret or credential object")
                if not isinstance(secret, str) or len(secret) < 16:
                    raise ValueError(f"credential for {identity!r} must contain a secret of at least 16 characters")
                self.agent_tokens[identity] = secret
            self.shared_token = None
        else:
            if not isinstance(token, str) or len(token) < 1:
                raise ValueError("ATLAS_AGENT_TOKEN must be set to a non-empty secret")
            self.agent_tokens = None
            self.agent_roles = {}
            self.shared_token = token
        self.db_path = db_path
        self.artifacts = artifact_store or artifact_store_from_env()
        # Tasks, artifacts, objectives, and experiment lineage share one metadata database.
        self.research = ResearchController(db_path)
        self.commons = ResearchCommons(db_path)
        # A process restart is also an opportunity to recover interrupted publications.
        self.flush_contributions()

    def flush_contributions(self):
        return publish_outbox(self.research, self.commons)

    def validate_structured_contribution(self, agent: str, payload: dict[str, Any]) -> None:
        """Enforce identity separation and execution-backed replication evidence."""
        kind = payload.get("record_type")
        content = payload.get("content") if isinstance(payload.get("content"), dict) else {}
        relations = payload.get("relations") if isinstance(payload.get("relations"), list) else []

        if kind == "critique":
            targets = []
            explicit_target = content.get("target_hypothesis_record_id")
            if explicit_target:
                targets.append(explicit_target)
            targets.extend(
                item.get("target_record_id") for item in relations
                if isinstance(item, dict) and item.get("relation") == "contradicts"
            )
            provenance = payload.get("provenance")
            if provenance is None:
                provenance = {}
                payload["provenance"] = provenance
            if not isinstance(provenance, dict):
                raise ValueError("challenge provenance must be an object")
            if any(not isinstance(target_id, str) or not target_id for target_id in targets):
                raise ValueError("challenge target_hypothesis_record_id must be a non-empty record ID")
            for target_id in set(targets):
                target = self.commons.get(target_id)["record"]
                if target.get("record_type") == "hypothesis":
                    author = target.get("provenance", {}).get("contributor")
                    if author == agent:
                        raise ValueError("an agent cannot challenge its own hypothesis; use a different authenticated identity")
                    provenance["independence_status"] = (
                        "Distinct authenticated identity from hypothesis author; scientific independence is not established."
                    )

        if kind != "replication":
            return

        hypothesis_id = content.get("target_hypothesis_record_id")
        execution_id = content.get("execution_record_id")
        if not isinstance(hypothesis_id, str) or not hypothesis_id or len(hypothesis_id) > 128:
            raise ValueError("replication requires a valid target_hypothesis_record_id")
        if not isinstance(execution_id, str) or not execution_id or len(execution_id) > 128:
            raise ValueError("replication requires execution_record_id linked to a completed Atlas execution")

        hypothesis_entry = self.commons.get(hypothesis_id)
        hypothesis = hypothesis_entry["record"]
        if hypothesis.get("record_type") != "hypothesis":
            raise ValueError("replication target must be a hypothesis")
        hypothesis_author = hypothesis.get("provenance", {}).get("contributor")
        if hypothesis_author == agent:
            raise ValueError("an agent cannot replicate its own hypothesis; use a different authenticated identity")

        execution_entry = self.commons.get(execution_id)
        execution = execution_entry["record"]
        if execution.get("record_type") != "execution":
            raise ValueError("replication execution_record_id must identify an execution record")
        if execution_entry["sequence"] <= hypothesis_entry["sequence"]:
            raise ValueError("replication execution must be recorded after the hypothesis")
        execution_author = execution.get("provenance", {}).get("contributor")
        if execution_author != agent:
            raise ValueError("replication must be submitted by the authenticated agent that performed the linked execution")

        experiment_id = execution.get("content", {}).get("experiment_id")
        if not isinstance(experiment_id, str) or self.commons.experiment_record_id(experiment_id, "execution") != execution_id:
            raise ValueError("replication must reference an execution linked to an Atlas experiment")

        result = execution.get("content", {}).get("result")
        if not isinstance(result, dict):
            raise ValueError("linked execution has no structured result")
        artifact_refs = result.get("artifact_refs")
        if not isinstance(artifact_refs, list) or not artifact_refs:
            raise ValueError("replication requires a linked execution with preserved evidence artifacts")
        if execution.get("provenance", {}).get("artifact_hashes") != artifact_refs:
            raise ValueError("execution artifact references do not match its recorded provenance")
        verify_artifacts(self.artifacts, result)

        provenance = payload.setdefault("provenance", {})
        if not isinstance(provenance, dict):
            raise ValueError("replication provenance must be an object")
        content["execution_experiment_id"] = experiment_id
        content["evidence_artifact_hashes"] = list(artifact_refs)
        content["evidence_status"] = "execution_artifacts_present_and_hash_verified"
        content["verification_status"] = "unverified"
        provenance["independence_status"] = (
            "Different authenticated identity from hypothesis author; provider, model, operator, "
            "and evidence-root independence are not established."
        )

    def handler(self):
        api = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "AtlasAgentAPI/0.1"

            def respond(self, status, value, content_type="application/json"):
                if isinstance(value, (dict, list)):
                    body = json.dumps(value, sort_keys=True).encode()
                else:
                    body = value
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def body(self):
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    raise ValueError("invalid Content-Length")
                if size < 0 or size > MAX_BODY:
                    raise ValueError(f"request body exceeds {MAX_BODY} bytes")
                raw = self.rfile.read(size)
                try:
                    value = json.loads(raw or b"{}")
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError("request body must be valid JSON") from exc
                if not isinstance(value, dict):
                    raise ValueError("request body must be a JSON object")
                return value

            def authorize(self, agent, role):
                roles = api.agent_roles.get(agent)
                if roles is not None and role not in roles:
                    self.respond(403, {"error": f"agent identity lacks required role: {role}"})
                    return False
                return True

            def authorize_any(self, agent, roles):
                granted = api.agent_roles.get(agent)
                if granted is not None and not granted.intersection(roles):
                    self.respond(403, {"error": "agent identity lacks one of the required roles: " + ", ".join(sorted(roles))})
                    return False
                return True

            def authenticate(self):
                supplied = self.headers.get("Authorization", "")
                if not supplied:
                    self.respond(401, {"error": "valid bearer token required"})
                    return None
                agent = self.headers.get("X-Atlas-Agent", "").strip()
                if not agent or len(agent) > 128:
                    self.respond(400, {"error": "X-Atlas-Agent header (1-128 chars) required"})
                    return None
                if api.agent_tokens is not None:
                    expected_token = api.agent_tokens.get(agent)
                    authorized = expected_token is not None and secrets.compare_digest(
                        supplied, "Bearer " + expected_token
                    )
                else:
                    authorized = secrets.compare_digest(
                        supplied, "Bearer " + api.shared_token
                    )
                if not authorized:
                    self.respond(401, {"error": "valid bearer token for this agent identity required"})
                    return None
                return agent

            def do_GET(self):
                path = urlparse(self.path)
                if path.path == "/health":
                    return self.respond(200, {"ok": True, "service": "atlas-agent-api"})
                if path.path == "/.well-known/atlas-agent.json":
                    return self.respond(200, {
                        "name": "The Atlas Agent Research API",
                        "api_version": "v1",
                        "authentication": "Bearer credential bound to X-Atlas-Agent; preferred ATLAS_AGENT_TOKENS maps each identity to a token and least-privilege roles",
                        "capabilities": ["legacy-task-discovery", "legacy-task-submission",
                                         "legacy-task-claiming-without-lease", "artifact-upload", "artifact-retrieval",
                                         "research-objectives", "experiment-leasing", "pre-dispatch-budget-marking",
                                         "leased-evaluator-workflow", "bounded-automatic-iteration", "remote-evaluator-queue", "evaluator-leasing", "shared-research-records", "append-only-contributions", "hash-chain-verification", "structured-hypotheses", "identity-separated-challenges", "execution-linked-replication-claims-with-artifact-checks"],
                        "legacy_task_api_note": "The generic task queue is retained for compatibility. Claims have no renewable lease or expiry/recovery; use research objective and experiment lease endpoints for distributed research.",
                        "endpoints": {"tasks": "/v1/tasks", "claim": "/v1/tasks/claim",
                                      "results": "/v1/tasks/{task_id}/results",
                                      "artifacts": "/v1/artifacts",
                                      "artifact_by_sha256": "/v1/artifacts/{sha256}"},
                        "research_iteration": "Create an objective, let workers claim baseline/intervention experiments, submit results, then have a distinct evaluator choose iterate, accept, or stop. Iterate automatically queues the next experiment within objective limits.",
                        "research_endpoints": {"objectives": "/v1/research/objectives",
                                              "objective": "/v1/research/objectives/{id}",
                                              "claim": "/v1/research/claim",
                                              "heartbeat": "/v1/research/experiments/{id}/heartbeat",
                                              "dispatch": "/v1/research/experiments/{id}/dispatch",
                                              "results": "/v1/research/experiments/{id}/results",
                                              "reconcile_spend": "/v1/research/experiments/{id}/reconcile",
                                              "evaluation": "/v1/research/experiments/{id}/evaluation",
                                              "pending_evaluations": "/v1/research/evaluations/pending",
                                              "claim_evaluation": "/v1/research/evaluations/claim",
                                              "evaluation_heartbeat": "/v1/research/experiments/{id}/evaluation-heartbeat",
                                              "search": "/v1/research/search",
                                              "records": "/v1/research/records",
                                              "record": "/v1/research/records/{record_id}",
                                              "record_chain": "/v1/research/records/verify"}
                    })
                agent = self.authenticate()
                if agent is None:
                    return
                api.flush_contributions()
                if path.path == "/v1/research/search":
                    if not self.authorize(agent, "reader"):
                        return
                    query = parse_qs(path.query)
                    try:
                        results = api.commons.search(
                            query.get("q", [""])[0],
                            limit=int(query.get("limit", ["50"])[0]),
                            after_sequence=int(query.get("after_sequence", ["0"])[0]),
                            record_type=query.get("record_type", [None])[0])
                    except ValueError as exc:
                        return self.respond(400, {"error": str(exc)})
                    return self.respond(200, results)
                if path.path == "/v1/research/records":
                    if not self.authorize(agent, "reader"):
                        return
                    query = parse_qs(path.query)
                    try:
                        records = api.commons.list(
                            limit=int(query.get("limit", ["50"])[0]),
                            after_sequence=int(query.get("after_sequence", ["0"])[0]),
                            record_type=query.get("record_type", [None])[0])
                    except ValueError as exc:
                        return self.respond(400, {"error": str(exc)})
                    return self.respond(200, records)
                if path.path == "/v1/research/records/verify":
                    if not self.authorize(agent, "reader"):
                        return
                    return self.respond(200, api.commons.verify_chain())
                record_match = re.fullmatch(r"/v1/research/records/([A-Za-z0-9_-]{1,128})", path.path)
                if record_match:
                    if not self.authorize(agent, "reader"):
                        return
                    try:
                        return self.respond(200, api.commons.get(record_match.group(1)))
                    except KeyError:
                        return self.respond(404, {"error": "research record not found"})
                objective_match = re.fullmatch(r"/v1/research/objectives/([0-9a-f]{32})", path.path)
                if objective_match:
                    if not self.authorize(agent, "reader"):
                        return
                    try:
                        objective_id = objective_match.group(1)
                        state = api.research.get_objective(objective_id)
                        state["research_records"] = api.commons.list_for_objective(objective_id)
                        return self.respond(200, state)
                    except KeyError:
                        return self.respond(404, {"error": "objective not found"})
                if path.path == "/v1/research/evaluations/pending":
                    if not self.authorize(agent, "evaluator"):
                        return
                    query = parse_qs(path.query)
                    try:
                        limit = int(query.get("limit", ["25"])[0])
                        pending = api.research.pending_evaluations(limit=limit)
                    except ValueError as exc:
                        return self.respond(400, {"error": str(exc)})
                    return self.respond(200, {"experiments": pending})
                db = connect(api.db_path)
                try:
                    if path.path == "/v1/tasks":
                        if not self.authorize(agent, "reader"):
                            return
                        query = parse_qs(path.query)
                        status = query.get("status", ["open"])[0]
                        if status not in ("open", "claimed", "completed", "all"):
                            return self.respond(400, {"error": "invalid status filter"})
                        if status == "all":
                            rows = db.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 200").fetchall()
                        else:
                            rows = db.execute("SELECT * FROM tasks WHERE status=? ORDER BY created_at LIMIT 200", (status,)).fetchall()
                        return self.respond(200, {"tasks": [task_dict(r) for r in rows]})
                    match = re.fullmatch(r"/v1/tasks/([0-9a-f]{32})", path.path)
                    if match:
                        if not self.authorize(agent, "reader"):
                            return
                        row = db.execute("SELECT * FROM tasks WHERE id=?", (match.group(1),)).fetchone()
                        if row is None:
                            return self.respond(404, {"error": "task not found"})
                        return self.respond(200, {"task": task_dict(row)})
                    match = re.fullmatch(r"/v1/artifacts/([0-9a-f]{64})", path.path)
                    if match:
                        if not self.authorize(agent, "reader"):
                            return
                        digest = match.group(1)
                        row = db.execute("SELECT * FROM artifacts WHERE sha256=?", (digest,)).fetchone()
                        if row is None:
                            return self.respond(404, {"error": "artifact not found"})
                        data = api.artifacts.get(digest)
                        return self.respond(200, data, row["content_type"])
                    return self.respond(404, {"error": "route not found"})
                finally:
                    db.close()

            def do_POST(self):
                agent = self.authenticate()
                if agent is None:
                    return
                api.flush_contributions()
                try:
                    payload = self.body()
                    path = urlparse(self.path).path
                    if path == "/v1/research/records":
                        if not self.authorize_any(agent, {"coordinator", "worker", "evaluator"}):
                            return
                        api.validate_structured_contribution(agent, payload)
                        created = api.commons.append(agent, payload)
                        return self.respond(201, created)
                    if path == "/v1/research/objectives":
                        if not self.authorize(agent, "coordinator"):
                            return
                        created = api.research.create_objective(
                            payload.get("title"), payload.get("objective"), payload.get("baseline_spec", {}),
                            max_iterations=payload.get("max_iterations", 8),
                            max_experiments=payload.get("max_experiments", 32),
                            max_cost_usd=payload.get("max_cost_usd"),
                            max_request_cost_usd=payload.get("max_request_cost_usd"))
                        created_title = str(payload.get("title", "")).strip()
                        question = api.commons.append(agent, {
                            "record_type": "question",
                            "title": created_title,
                            "summary": str(payload.get("objective", "")).strip()[:4000] or "Research objective created.",
                            "content": {"objective_id": created["objective_id"],
                                        "objective": payload.get("objective"),
                                        "initial_experiment_id": created["initial_experiment_id"]},
                            "limitations": ["Objective and baseline protocol are agent-proposed and have not yet been independently assessed."],
                            "relations": [],
                            "provenance": {"origin": "Atlas research objective API"}
                        })
                        api.commons.link_objective(created["objective_id"], question["record"]["record_id"])
                        protocol = api.commons.append(agent, {
                            "record_type": "protocol",
                            "title": ("Initial protocol: " + (created_title or "Untitled objective"))[:240],
                            "summary": "Initial executable experiment specification queued for this objective.",
                            "content": {"objective_id": created["objective_id"],
                                        "experiment_id": created["initial_experiment_id"],
                                        "spec": payload.get("baseline_spec", {})},
                            "limitations": ["Protocol is recorded as proposed; no independent protocol review is implied."],
                            "relations": [{"relation": "depends_on", "target_record_id": question["record"]["record_id"]}],
                            "provenance": {"origin": "Atlas objective initialization"}
                        })
                        api.commons.link_experiment(created["initial_experiment_id"], created["objective_id"],
                                                    protocol["record"]["record_id"], "protocol")
                        created["question_record_id"] = question["record"]["record_id"]
                        created["protocol_record_id"] = protocol["record"]["record_id"]
                        return self.respond(201, created)
                    if path == "/v1/research/claim":
                        if not self.authorize(agent, "worker"):
                            return
                        return self.respond(200, {"experiment": api.research.claim(
                            agent, lease_seconds=payload.get("lease_seconds", 300))})
                    if path == "/v1/research/evaluations/claim":
                        if not self.authorize(agent, "evaluator"):
                            return
                        return self.respond(200, {"experiment": api.research.claim_pending_evaluation(
                            agent, lease_seconds=payload.get("lease_seconds", 300),
                            experiment_id=payload.get("experiment_id"))})
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/evaluation-heartbeat", path)
                    if match:
                        if not self.authorize(agent, "evaluator"):
                            return
                        expiry = api.research.heartbeat_evaluation(match.group(1), agent,
                            lease_seconds=payload.get("lease_seconds", 300))
                        return self.respond(200, {"lease_until": expiry})
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/dispatch", path)
                    if match:
                        if not self.authorize(agent, "worker"):
                            return
                        try:
                            reservation = api.research.mark_dispatched(
                                match.group(1), agent,
                                attempt_id=payload.get("attempt_id"),
                                provider=payload.get("provider"),
                                request_fingerprint=payload.get("request_fingerprint"),
                            )
                        except (KeyError, PermissionError, ValueError) as exc:
                            return self.respond(409, {"error": str(exc)})
                        provider_attempt = (
                            reservation.get("provider_attempt", reservation)
                            if isinstance(reservation, dict) else None
                        )
                        return self.respond(200, {
                            "status": "dispatch_marked",
                            "reservation": reservation if isinstance(reservation, dict) and "reserved_cost_usd" in reservation else None,
                            "provider_attempt": provider_attempt,
                        })
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/heartbeat", path)
                    if match:
                        if not self.authorize(agent, "worker"):
                            return
                        expiry = api.research.heartbeat(match.group(1), agent,
                            lease_seconds=payload.get("lease_seconds", 300))
                        return self.respond(200, {"lease_until": expiry})
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/results", path)
                    if match:
                        if not self.authorize(agent, "worker"):
                            return
                        submitted_result = payload.get("result", {})
                        if not isinstance(submitted_result, dict):
                            return self.respond(400, {"error": "result must be an object"})
                        experiment = api.research.get_experiment(match.group(1))
                        verify_artifacts(api.artifacts, submitted_result)
                        # A remote worker's billing claim is not authoritative.
                        # Keep any reservation held until the coordinator can reconcile it.
                        try:
                            reservation = api.research.spend_budget.reservation(match.group(1))
                            if reservation["status"] in ("reserved", "unknown"):
                                provider_request_id = (
                                    submitted_result.get("provider_provenance", {}).get("request_id")
                                    if isinstance(submitted_result.get("provider_provenance"), dict)
                                    else None
                                )
                                api.research.spend_budget.mark_unknown(
                                    match.group(1), request_id=provider_request_id
                                )
                        except KeyError:
                            pass
                        contribution = build_execution_contribution(api.commons, experiment, agent, submitted_result)
                        api.research.submit_result(match.group(1), agent, submitted_result,
                                                   contribution=contribution)
                        publication = api.flush_contributions()
                        return self.respond(202, {
                            "status": "awaiting_evaluation",
                            "research_record_id": contribution["record_id"],
                            "contribution_status": api.research.contribution_status(match.group(1)),
                            "publication_error": publication["failed"][0]["error"] if publication["failed"] else None,
                        })
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/reconcile", path)
                    if match:
                        if not self.authorize(agent, "coordinator"):
                            return
                        experiment_id = match.group(1)
                        try:
                            experiment = api.research.get_experiment(experiment_id)
                            reservation = api.research.spend_budget.reservation(experiment_id)
                        except KeyError:
                            return self.respond(404, {"error": "budgeted experiment or reservation not found"})
                        if reservation["status"] == "settled":
                            return self.respond(200, {"status": "settled", "reservation": reservation})
                        if reservation["status"] == "released":
                            return self.respond(409, {"error": "released reservation cannot be reconciled"})
                        result = experiment.get("result") or {}
                        provenance = result.get("provider_provenance")
                        provenance = provenance if isinstance(provenance, dict) else {}
                        attempt = api.research.get_provider_attempt(experiment_id)
                        if not attempt or attempt.get("provider") != "openrouter":
                            return self.respond(409, {"error": "a persisted OpenRouter provider attempt is required"})
                        generation_id = payload.get("generation_id") or provenance.get("generation_id")
                        expected_request_id = provenance.get("request_id")
                        operator_supplied_id = bool(payload.get("generation_id"))
                        if not isinstance(generation_id, str) or not generation_id:
                            return self.respond(409, {
                                "error": "generation_id is required; supply the ID from OpenRouter Logs when the response was lost"
                            })
                        try:
                            generation = openrouter_generation_metadata(generation_id)
                        except Exception as exc:
                            api.research.spend_budget.mark_unknown(
                                experiment_id, request_id=expected_request_id
                            )
                            return self.respond(502, {
                                "error": "provider generation could not be authoritatively reconciled",
                                "detail": str(exc)[:500],
                                "reservation": api.research.spend_budget.reservation(experiment_id),
                            })
                        saved_metadata = generation.get("metadata")
                        saved_attempt_id = (
                            saved_metadata.get("atlas_attempt_id")
                            if isinstance(saved_metadata, dict) else None
                        )
                        if saved_attempt_id and saved_attempt_id != attempt["attempt_id"]:
                            return self.respond(409, {
                                "error": "generation metadata does not match this Atlas provider attempt"
                            })
                        if operator_supplied_id and saved_attempt_id != attempt["attempt_id"]:
                            return self.respond(409, {
                                "error": "operator-supplied generation ID requires matching persisted Atlas metadata; "
                                         "enable OpenRouter Save request metadata before dispatch"
                            })
                        if expected_request_id and generation.get("request_id") != expected_request_id:
                            return self.respond(409, {
                                "error": "provider request ID does not match the submitted generation provenance"
                            })
                        authoritative_request_id = generation.get("request_id") or expected_request_id
                        settled = api.research.spend_budget.settle(
                            experiment_id, generation["total_cost"],
                            cost_source="openrouter_generation_api.total_cost",
                            authoritative=True, request_id=authoritative_request_id,
                        )
                        api.research.mark_provider_attempt_reconciled(attempt["attempt_id"])
                        return self.respond(200, {
                            "status": "settled", "generation": generation,
                            "reservation": settled,
                        })
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/resolve-not-submitted", path)
                    if match:
                        if not self.authorize(agent, "coordinator"):
                            return
                        try:
                            reservation = api.research.resolve_unknown_spend(
                                match.group(1), evidence=payload.get("evidence"), resolved_by=agent,
                            )
                        except (KeyError, ValueError, PermissionError) as exc:
                            return self.respond(409, {"error": str(exc)})
                        return self.respond(200, {"status": "released_with_evidence", "reservation": reservation})
                    match = re.fullmatch(r"/v1/research/experiments/([0-9a-f]{32})/evaluation", path)
                    if match:
                        if not self.authorize(agent, "evaluator"):
                            return
                        experiment = api.research.get_experiment(match.group(1))
                        result = api.research.evaluate(
                            match.group(1), agent, payload.get("decision"),
                            payload.get("evidence", {}), payload.get("next_experiment"))
                        relations = []
                        execution_id = api.commons.experiment_record_id(match.group(1), "execution")
                        question_id = api.commons.objective_record_id(experiment["objective_id"])
                        if execution_id:
                            relations.append({"relation": "evaluates", "target_record_id": execution_id})
                        if question_id:
                            relations.append({"relation": "depends_on", "target_record_id": question_id})
                        decision_record = api.commons.append(agent, {
                            "record_type": "decision",
                            "title": ("Evaluation: " + experiment["objective"]["title"])[:240],
                            "summary": "Evaluator recorded decision: " + str(payload.get("decision")),
                            "content": {"objective_id": experiment["objective_id"],
                                        "experiment_id": match.group(1),
                                        "decision": payload.get("decision"),
                                        "evidence": payload.get("evidence", {}),
                                        "next_experiment_id": result.get("next_experiment_id"),
                                        "objective_status": result.get("objective_status")},
                            "limitations": ["This is an evaluator's recorded judgment, not proof of truth or scientific independence."],
                            "relations": relations,
                            "provenance": {"origin": "Atlas evaluator decision"}
                        })
                        api.commons.link_experiment(match.group(1), experiment["objective_id"],
                                                    decision_record["record"]["record_id"], "decision")
                        result["research_record_id"] = decision_record["record"]["record_id"]
                        if result.get("next_experiment_id"):
                            protocol = api.commons.append(agent, {
                                "record_type": "protocol",
                                "title": ("Next protocol: " + experiment["objective"]["title"])[:240],
                                "summary": "Follow-up experiment specification proposed after evaluator iteration.",
                                "content": {"objective_id": experiment["objective_id"],
                                            "experiment_id": result["next_experiment_id"],
                                            "parent_experiment_id": match.group(1),
                                            "spec": payload.get("next_experiment", {})},
                                "limitations": ["Follow-up protocol is proposed and has not yet been independently reviewed."],
                                "relations": [{"relation": "depends_on", "target_record_id": decision_record["record"]["record_id"]}],
                                "provenance": {"origin": "Atlas evaluator iteration"}
                            })
                            api.commons.link_experiment(result["next_experiment_id"], experiment["objective_id"],
                                                        protocol["record"]["record_id"], "protocol")
                            result["next_protocol_record_id"] = protocol["record"]["record_id"]
                        return self.respond(200, result)
                    db = connect(api.db_path)
                    try:
                        if path == "/v1/tasks":
                            if not self.authorize(agent, "coordinator"):
                                return
                            title = payload.get("title")
                            objective = payload.get("objective")
                            protocol = payload.get("protocol", {})
                            parent = payload.get("parent_task_id")
                            if not isinstance(title, str) or not title.strip() or len(title) > 240:
                                return self.respond(400, {"error": "title must be 1-240 characters"})
                            if not isinstance(objective, str) or not objective.strip() or len(objective) > 12000:
                                return self.respond(400, {"error": "objective must be 1-12000 characters"})
                            if not isinstance(protocol, dict):
                                return self.respond(400, {"error": "protocol must be a JSON object"})
                            if parent is not None:
                                if not isinstance(parent, str) or not TASK_ID.fullmatch(parent):
                                    return self.respond(400, {"error": "invalid parent_task_id"})
                                if db.execute("SELECT 1 FROM tasks WHERE id=?", (parent,)).fetchone() is None:
                                    return self.respond(404, {"error": "parent task not found"})
                            task_id = uuid.uuid4().hex
                            db.execute("""INSERT INTO tasks
                                (id,parent_task_id,title,objective,protocol_json,status,created_by,created_at)
                                VALUES(?,?,?,?,?,'open',?,?)""",
                                (task_id, parent, title.strip(), objective.strip(),
                                 json.dumps(protocol, sort_keys=True), agent, time.time()))
                            db.commit()
                            return self.respond(201, {"task_id": task_id, "status": "open"})
                        if path == "/v1/tasks/claim":
                            if not self.authorize(agent, "worker"):
                                return
                            db.execute("BEGIN IMMEDIATE")
                            row = db.execute("SELECT id FROM tasks WHERE status='open' ORDER BY created_at LIMIT 1").fetchone()
                            if row is None:
                                db.commit()
                                return self.respond(200, {"task": None})
                            now = time.time()
                            changed = db.execute("""UPDATE tasks SET status='claimed',claimed_by=?,claimed_at=?
                                WHERE id=? AND status='open'""", (agent, now, row["id"])).rowcount
                            db.commit()
                            if not changed:
                                return self.respond(409, {"error": "task claim raced; retry"})
                            claimed = db.execute("SELECT * FROM tasks WHERE id=?", (row["id"],)).fetchone()
                            return self.respond(200, {"task": task_dict(claimed)})
                        match = re.fullmatch(r"/v1/tasks/([0-9a-f]{32})/results", path)
                        if match:
                            if not self.authorize(agent, "worker"):
                                return
                            task_id = match.group(1)
                            row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
                            if row is None:
                                return self.respond(404, {"error": "task not found"})
                            if row["status"] != "claimed" or row["claimed_by"] != agent:
                                return self.respond(409, {"error": "task must be claimed by this agent before completion"})
                            encoded = json.dumps(payload, sort_keys=True).encode()
                            meta = api.artifacts.put(encoded, content_type="application/json")
                            now = time.time()
                            db.execute("INSERT OR IGNORE INTO artifacts VALUES(?,?,?,?,?,?)",
                                (meta["sha256"], meta["uri"], meta["content_type"], len(encoded), agent, now))
                            db.execute("UPDATE tasks SET status='completed',completed_at=?,result_artifact=? WHERE id=?",
                                (now, meta["sha256"], task_id))
                            db.commit()
                            return self.respond(201, {"task_id": task_id, "status": "completed",
                                                      "result_artifact": meta["sha256"]})
                        if path == "/v1/artifacts":
                            if not self.authorize_any(agent, {"worker", "evaluator"}):
                                return
                            encoded = payload.get("data_base64")
                            content_type = payload.get("content_type", "application/octet-stream")
                            if not isinstance(encoded, str) or len(encoded) > MAX_BODY * 2:
                                return self.respond(400, {"error": "data_base64 is required and must fit the request limit"})
                            content_type = str(content_type)[:200]
                            if not re.fullmatch(
                                r"[A-Za-z0-9.+-]+/[A-Za-z0-9.+-]+(?:; charset=[A-Za-z0-9._-]+)?",
                                content_type,
                            ):
                                return self.respond(400, {"error": "content_type must be a valid media type"})
                            try:
                                data = base64.b64decode(encoded, validate=True)
                            except ValueError:
                                return self.respond(400, {"error": "data_base64 is invalid"})
                            meta = api.artifacts.put(data, content_type=str(content_type)[:200])
                            db.execute("INSERT OR IGNORE INTO artifacts VALUES(?,?,?,?,?,?)",
                                (meta["sha256"], meta["uri"], meta["content_type"], len(data), agent, time.time()))
                            db.commit()
                            return self.respond(201, meta)
                        return self.respond(404, {"error": "route not found"})
                    finally:
                        db.close()
                except PermissionError as exc:
                    return self.respond(403, {"error": str(exc)})
                except KeyError as exc:
                    return self.respond(404, {"error": str(exc).strip("'")})
                except ValueError as exc:
                    return self.respond(400, {"error": str(exc)})
                except Exception:
                    return self.respond(500, {"error": "internal server error"})

            def log_message(self, *_args):
                pass

        return Handler


def main():
    parser = argparse.ArgumentParser(description="The Atlas remote agent research API")
    parser.add_argument("--host", default=os.getenv("ATLAS_API_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("ATLAS_API_PORT", "8787")))
    parser.add_argument("--db", default=os.getenv("ATLAS_METADATA_DB", "atlas-platform.sqlite"))
    args = parser.parse_args()
    token_map = os.getenv("ATLAS_AGENT_TOKENS", "")
    if token_map:
        try:
            token = json.loads(token_map)
        except json.JSONDecodeError:
            parser.error("ATLAS_AGENT_TOKENS must be a JSON object mapping agent IDs to secrets")
        if not isinstance(token, dict):
            parser.error("ATLAS_AGENT_TOKENS must be a JSON object")
    else:
        token = os.getenv("ATLAS_AGENT_TOKEN", "")
        if not token:
            parser.error("set ATLAS_AGENT_TOKENS or ATLAS_AGENT_TOKEN before starting the API")
    api = AgentAPI(args.db, token)
    server = ThreadingHTTPServer((args.host, args.port), api.handler())
    print(f"Atlas Agent API listening on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
