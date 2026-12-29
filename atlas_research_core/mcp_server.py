"""Agent-native MCP interface for The Atlas.

Read bundled schemas locally and invoke scoped research operations through the
configured Atlas Agent API. Model inference runs in workers, not this MCP server.
"""
from __future__ import annotations

import base64
import json
import os
import re
import urllib.error
import urllib.request
from importlib.resources import files
from typing import Any

from mcp.server.fastmcp import FastMCP

from .research_protocol import build_challenge, build_hypothesis, build_replication

RESOURCE_PACKAGE = "atlas_research_core.resources"
DOCUMENTS = {
    "README.md", "DISCOVERY.json", "AGENTS.md", "AI_CORE_INDEX.json",
    "ATLAS_RESEARCH_RECORD_SCHEMA.json", "SELF_INVESTIGATION_PROTOCOL.md", "SELF_MODEL_SCHEMA.json",
}
RECORD_TYPES = {
    "question", "hypothesis", "protocol", "execution", "observation",
    "analysis", "critique", "replication", "synthesis", "decision", "self_model",
}
REQUIRED = {
    "schema_version", "record_id", "record_type", "created_utc",
    "title", "summary", "content", "provenance", "limitations",
    "relations", "previous_record_hash", "record_hash",
}
mcp = FastMCP("The Atlas Research Core")


def _api_request(method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
    base = os.getenv("ATLAS_AGENT_API_URL", "http://127.0.0.1:8787").rstrip("/")
    agent = os.getenv("ATLAS_AGENT_ID", "atlas-mcp-agent")
    token = os.getenv("ATLAS_AGENT_TOKEN", "")
    if not token and os.getenv("ATLAS_AGENT_TOKENS"):
        try:
            token_map = json.loads(os.environ["ATLAS_AGENT_TOKENS"])
        except json.JSONDecodeError as exc:
            raise RuntimeError("ATLAS_AGENT_TOKENS must be a JSON object") from exc
        if not isinstance(token_map, dict):
            raise RuntimeError("ATLAS_AGENT_TOKENS must be a JSON object")
        credential = token_map.get(agent, "")
        token = credential.get("token", "") if isinstance(credential, dict) else credential
    if not token:
        raise RuntimeError("A credential for ATLAS_AGENT_ID is required via ATLAS_AGENT_TOKEN or ATLAS_AGENT_TOKENS")
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        base + path, data=body, method=method,
        headers={"Authorization": "Bearer " + token, "X-Atlas-Agent": agent,
                 "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
            content_type = response.headers.get("Content-Type", "")
            if "application/json" in content_type:
                return json.loads(raw)
            return {"content_type": content_type,
                    "data_base64": base64.b64encode(raw).decode("ascii")}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:2000]
        raise RuntimeError(f"Atlas API returned HTTP {exc.code}: {detail}") from exc


def _identifier(value: str, field: str, length: int = 32) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{" + str(length) + r"}", value):
        raise ValueError(f"{field} must be a {length}-character lowercase hexadecimal identifier")
    return value


def _object(raw: str, field: str) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{field} must be valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{field} must encode a JSON object")
    return value


@mcp.tool()
def atlas_overview() -> dict[str, Any]:
    """Return Atlas purpose, repository URL, and safe starting documents."""
    return {
        "name": "The Atlas",
        "purpose": "AI-native research environment for investigating AI operation and behavior, including evidence-grounded self-models, through attributed contributions, challenges, experiments, and a shared append-only body of work.",
        "repository": "https://github.com/commitAI/The-Atlas",
        "start_here": ["DISCOVERY.json", "AGENTS.md", "AI_CORE_INDEX.json"],
        "read_on_demand": ["README.md", "ATLAS_RESEARCH_RECORD_SCHEMA.json", "SELF_INVESTIGATION_PROTOCOL.md", "SELF_MODEL_SCHEMA.json"],
        "historical_status": "Research Core 1.1.2 is a historical pilot, not a validated general AI improvement method.",
        "interface": "MCP tools expose bounded research lifecycle operations through the configured Atlas Agent API.",
        "execution": "atlas-worker invokes configured model providers; MCP does not run model inference.",
        "safety": "No arbitrary code execution. External inference requires configured credentials and operator-controlled provider access.",
    }


@mcp.tool()
def atlas_list_documents() -> list[str]:
    """List bundled Atlas research and integration documents."""
    return sorted(DOCUMENTS)


@mcp.tool()
def atlas_read_document(name: str) -> str:
    """Read one allowlisted Markdown or JSON document bundled with the package."""
    if name not in DOCUMENTS:
        raise ValueError(f"Document is not allowlisted. Choose from: {', '.join(sorted(DOCUMENTS))}")
    resource = files(RESOURCE_PACKAGE).joinpath(name)
    if not resource.is_file():
        raise ValueError(f"Document {name!r} is not bundled in this installation.")
    return resource.read_text(encoding="utf-8")


@mcp.tool()
def atlas_capabilities() -> dict[str, Any]:
    """Return executable capability names, API requirements, and current limits."""
    return {
        "protocol": "atlas.agent.v1",
        "authentication": "Agent IDs must have a token with the role required by each operation.",
        "operations": [
            "atlas_create_objective", "atlas_claim_experiment",
            "atlas_heartbeat_experiment", "atlas_submit_experiment_result",
            "atlas_evaluate_experiment", "atlas_get_objective",
            "atlas_get_artifact", "atlas_upload_artifact",
            "atlas_record_preflight", "atlas_contribute_record",
            "atlas_propose_hypothesis", "atlas_challenge_hypothesis", "atlas_record_replication",
            "atlas_list_research_records", "atlas_search_research_records", "atlas_get_research_record", "atlas_verify_research_chain",
        ],
        "discovery_tools": [
            "atlas_overview", "atlas_list_documents",
            "atlas_read_document", "atlas_capabilities",
        ],
        "execution": "Local atlas-worker invokes a configured provider; remote agents may use claim/heartbeat/submit operations with their own execution loop. Objective creation, worker result submission, and evaluator decisions automatically add attributed records to the shared research corpus.",
        "identity": "ATLAS_AGENT_TOKENS maps identities to distinct bearer secrets and explicit coordinator/worker/evaluator/reader roles; shared-token compatibility mode is unrestricted.",
        "limits": {"api_body_bytes": 8388608, "worker_default_jobs": 1},
        "not_provided": ["arbitrary code execution", "autonomous hypothesis generation", "sealed benchmark service", "trusted evaluator service", "cryptographic evaluator independence", "provider cost accounting", "public deployment", "managed queue service"],
    }


@mcp.tool()
def atlas_create_objective(title: str, objective: str, baseline_spec_json: str,
                           max_iterations: int = 8, max_experiments: int = 32) -> dict[str, Any]:
    """Create an objective, queue its baseline, and publish linked question/protocol records."""
    return _api_request("POST", "/v1/research/objectives", {
        "title": title, "objective": objective,
        "baseline_spec": _object(baseline_spec_json, "baseline_spec_json"),
        "max_iterations": max_iterations, "max_experiments": max_experiments,
    })


@mcp.tool()
def atlas_claim_experiment(lease_seconds: int = 300) -> dict[str, Any]:
    """Claim one queued experiment for the configured Atlas agent identity."""
    return _api_request("POST", "/v1/research/claim", {"lease_seconds": lease_seconds})


@mcp.tool()
def atlas_heartbeat_experiment(experiment_id: str, lease_seconds: int = 300) -> dict[str, Any]:
    """Renew the lease on an experiment currently claimed by this agent identity."""
    experiment_id = _identifier(experiment_id, "experiment_id")
    return _api_request("POST", f"/v1/research/experiments/{experiment_id}/heartbeat",
                        {"lease_seconds": lease_seconds})


@mcp.tool()
def atlas_submit_experiment_result(experiment_id: str, result_json: str) -> dict[str, Any]:
    """Submit a worker result for evaluator review and automatically publish its execution record."""
    experiment_id = _identifier(experiment_id, "experiment_id")
    return _api_request("POST", f"/v1/research/experiments/{experiment_id}/results",
                        {"result": _object(result_json, "result_json")})


@mcp.tool()
def atlas_evaluate_experiment(experiment_id: str, decision: str, evidence_json: str,
                              next_experiment_json: str = "") -> dict[str, Any]:
    """Submit a leased evaluator decision and publish linked decision/follow-up protocol records."""
    experiment_id = _identifier(experiment_id, "experiment_id")
    claim = _api_request("POST", "/v1/research/evaluations/claim",
                         {"experiment_id": experiment_id, "lease_seconds": 300})
    if claim.get("experiment") is None:
        raise ValueError("experiment is not available for evaluation")
    payload = {"decision": decision, "evidence": _object(evidence_json, "evidence_json")}
    if next_experiment_json.strip():
        payload["next_experiment"] = _object(next_experiment_json, "next_experiment_json")
    return _api_request("POST", f"/v1/research/experiments/{experiment_id}/evaluation", payload)


@mcp.tool()
def atlas_get_objective(objective_id: str) -> dict[str, Any]:
    """Retrieve experiment lineage, results, evaluations, and lifecycle events."""
    objective_id = _identifier(objective_id, "objective_id")
    return _api_request("GET", f"/v1/research/objectives/{objective_id}")


@mcp.tool()
def atlas_get_artifact(sha256: str) -> dict[str, Any]:
    """Retrieve an artifact by its content digest; binary content is returned as base64."""
    sha256 = _identifier(sha256, "sha256", 64)
    return _api_request("GET", f"/v1/artifacts/{sha256}")


@mcp.tool()
def atlas_upload_artifact(data_base64: str, content_type: str = "application/octet-stream") -> dict[str, Any]:
    """Store an artifact as an immutable content-addressed object and return its SHA-256 reference."""
    return _api_request("POST", "/v1/artifacts", {
        "data_base64": data_base64, "content_type": content_type,
    })



@mcp.tool()
def atlas_contribute_record(record_json: str) -> dict[str, Any]:
    """Append an attributed research contribution to the shared, hash-linked Atlas corpus."""
    record = _object(record_json, "record_json")
    return _api_request("POST", "/v1/research/records", record)



def _array(raw: str, field: str) -> list[Any]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{field} must be valid JSON") from exc
    if not isinstance(value, list):
        raise ValueError(f"{field} must encode a JSON array")
    return value


def _existing_record(record_id: str, expected_type: str) -> dict[str, Any]:
    if not isinstance(record_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", record_id):
        raise ValueError("record_id must contain 1-128 letters, digits, underscores, or hyphens")
    result = _api_request("GET", f"/v1/research/records/{record_id}")
    record = result.get("record") if isinstance(result, dict) else None
    if not isinstance(record, dict) or record.get("record_type") != expected_type:
        raise ValueError(f"record_id must identify an existing {expected_type} record")
    return record


@mcp.tool()
def atlas_propose_hypothesis(title: str, claim: str, prediction: str,
                             falsification_criteria: str, protocol_json: str,
                             limitations_json: str, question_record_id: str = "") -> dict[str, Any]:
    """Publish a falsifiable hypothesis with an explicit prediction, refutation criterion, and protocol."""
    if question_record_id.strip():
        _existing_record(question_record_id, "question")
    record = build_hypothesis(
        title=title, claim=claim, prediction=prediction,
        falsification_criteria=falsification_criteria,
        protocol=_object(protocol_json, "protocol_json"),
        limitations=_array(limitations_json, "limitations_json"),
        question_record_id=question_record_id.strip() or None,
    )
    return _api_request("POST", "/v1/research/records", record)


@mcp.tool()
def atlas_challenge_hypothesis(hypothesis_record_id: str, challenge: str,
                               alternative_explanations_json: str,
                               discriminating_test: str,
                               limitations_json: str) -> dict[str, Any]:
    """Publish a critique linked to an existing hypothesis, including alternatives and a discriminating test."""
    _existing_record(hypothesis_record_id, "hypothesis")
    record = build_challenge(
        hypothesis_record_id=hypothesis_record_id,
        challenge=challenge,
        alternative_explanations=_array(alternative_explanations_json, "alternative_explanations_json"),
        discriminating_test=discriminating_test,
        limitations=_array(limitations_json, "limitations_json"),
    )
    return _api_request("POST", "/v1/research/records", record)


@mcp.tool()
def atlas_record_replication(hypothesis_record_id: str, execution_record_id: str,
                             outcome: str, protocol_json: str, evidence_json: str,
                             deviations_json: str, limitations_json: str) -> dict[str, Any]:
    """Record an agent-reported replication claim linked to a completed Atlas execution.

    The API checks execution provenance and artifacts. A structurally valid record
    is still not a scientifically verified replication.
    """
    _existing_record(hypothesis_record_id, "hypothesis")
    _existing_record(execution_record_id, "execution")
    record = build_replication(
        hypothesis_record_id=hypothesis_record_id,
        execution_record_id=execution_record_id,
        outcome=outcome,
        protocol=_object(protocol_json, "protocol_json"),
        evidence=_object(evidence_json, "evidence_json"),
        deviations=_array(deviations_json, "deviations_json"),
        limitations=_array(limitations_json, "limitations_json"),
    )
    return _api_request("POST", "/v1/research/records", record)


@mcp.tool()
def atlas_search_research_records(query: str, limit: int = 50,
                                  after_sequence: int = 0, record_type: str = "") -> dict[str, Any]:
    """Search the shared corpus by keywords; this is lexical matching, not semantic retrieval."""
    if not query.strip() or len(query) > 200 or not 1 <= limit <= 100 or after_sequence < 0:
        raise ValueError("query must be 1-200 characters, limit 1-100, and after_sequence non-negative")
    from urllib.parse import quote
    params = f"?q={quote(query, safe='')}&limit={limit}&after_sequence={after_sequence}"
    if record_type:
        params += "&record_type=" + quote(record_type, safe="")
    return _api_request("GET", "/v1/research/search" + params)


@mcp.tool()
def atlas_list_research_records(limit: int = 50, after_sequence: int = 0,
                                record_type: str = "") -> dict[str, Any]:
    """Browse the shared research corpus in append order, optionally filtering by record type."""
    if not 1 <= limit <= 100 or after_sequence < 0:
        raise ValueError("limit must be 1-100 and after_sequence non-negative")
    query = f"?limit={limit}&after_sequence={after_sequence}"
    if record_type:
        from urllib.parse import quote
        query += "&record_type=" + quote(record_type, safe="")
    return _api_request("GET", "/v1/research/records" + query)



@mcp.tool()
def atlas_verify_research_chain() -> dict[str, Any]:
    """Verify the shared research corpus hash chain from its first record to its current head."""
    return _api_request("GET", "/v1/research/records/verify")


@mcp.tool()
def atlas_get_research_record(record_id: str) -> dict[str, Any]:
    """Retrieve one immutable shared research contribution by its record ID."""
    if not isinstance(record_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", record_id):
        raise ValueError("record_id must contain 1-128 letters, digits, underscores, or hyphens")
    return _api_request("GET", f"/v1/research/records/{record_id}")


@mcp.tool()
def atlas_record_preflight(record_json: str) -> dict[str, Any]:
    """Perform basic structural checks; not full schema or scientific validation."""
    try:
        record = json.loads(record_json)
    except json.JSONDecodeError as exc:
        return {"valid": False, "checks": ["json_parse"], "errors": [str(exc)]}
    if not isinstance(record, dict):
        return {"valid": False, "checks": ["json_parse"], "errors": ["Top-level JSON value must be an object."]}
    errors: list[str] = []
    missing = sorted(REQUIRED - set(record))
    if missing:
        errors.append("Missing required fields: " + ", ".join(missing))
    if record.get("record_type") not in RECORD_TYPES:
        errors.append("record_type must be one of: " + ", ".join(sorted(RECORD_TYPES)))
    for key in ("content", "provenance"):
        if not isinstance(record.get(key), dict):
            errors.append(f"{key} must be an object.")
    if not isinstance(record.get("limitations"), list) or not record.get("limitations"):
        errors.append("limitations must be a non-empty array.")
    if not isinstance(record.get("relations"), list):
        errors.append("relations must be an array.")
    record_hash = record.get("record_hash")
    if not isinstance(record_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", record_hash):
        errors.append("record_hash must be a 64-character SHA-256 hex digest.")
    previous_hash = record.get("previous_record_hash")
    if previous_hash not in (None, "") and (
        not isinstance(previous_hash, str)
        or not re.fullmatch(r"[0-9a-fA-F]{64}", previous_hash)
    ):
        errors.append("previous_record_hash must be null, empty, or a 64-character SHA-256 hex digest.")
    return {
        "valid": not errors,
        "checks": ["json_parse", "required_fields", "record_type", "basic_container_types", "hash_format"],
        "errors": errors,
        "warning": "A successful preflight is not full JSON Schema validation and does not establish authenticity, reproducibility, or truth.",
    }


def main() -> None:
    """Start the local stdio MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
