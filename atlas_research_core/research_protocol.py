"""Typed builders for hypothesis, challenge, and evidence-linked replication records.

These builders standardize contributions. They do not determine scientific truth.
"""
from __future__ import annotations

from typing import Any


def _text(value: Any, field: str, maximum: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f"{field} must be 1-{maximum} characters")
    return value.strip()


def _strings(value: Any, field: str, *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list) or (not allow_empty and not value):
        raise ValueError(f"{field} must be " + ("an array" if allow_empty else "a non-empty array"))
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field} must contain only non-empty strings")
    return [item.strip() for item in value]


def _object(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def _limitations(value: Any) -> list[str]:
    return _strings(value, "limitations")


def build_hypothesis(
    *, title: str, claim: str, prediction: str, falsification_criteria: str,
    protocol: dict[str, Any], limitations: list[str],
    question_record_id: str | None = None,
) -> dict[str, Any]:
    """Build a falsifiable hypothesis contribution, optionally linked to a question."""
    title = _text(title, "title", 240)
    claim = _text(claim, "claim", 4000)
    prediction = _text(prediction, "prediction", 4000)
    falsification_criteria = _text(falsification_criteria, "falsification_criteria", 4000)
    protocol = _object(protocol, "protocol")
    limitations = _limitations(limitations)
    relations = []
    if question_record_id is not None:
        question_record_id = _text(question_record_id, "question_record_id", 128)
        relations.append({"relation": "depends_on", "target_record_id": question_record_id})
    return {
        "record_type": "hypothesis",
        "title": title,
        "summary": claim,
        "content": {
            "claim": claim,
            "prediction": prediction,
            "falsification_criteria": falsification_criteria,
            "proposed_protocol": protocol,
        },
        "limitations": limitations,
        "relations": relations,
        "provenance": {"origin": "Structured Atlas hypothesis contribution"},
    }


def build_challenge(
    *, hypothesis_record_id: str, challenge: str,
    alternative_explanations: list[str], discriminating_test: str,
    limitations: list[str],
) -> dict[str, Any]:
    """Build a challenge; API validation enforces a different authenticated identity."""
    hypothesis_record_id = _text(hypothesis_record_id, "hypothesis_record_id", 128)
    challenge = _text(challenge, "challenge", 4000)
    alternatives = _strings(alternative_explanations, "alternative_explanations")
    discriminating_test = _text(discriminating_test, "discriminating_test", 4000)
    return {
        "record_type": "critique",
        "title": "Challenge to hypothesis " + hypothesis_record_id,
        "summary": challenge,
        "content": {
            "target_hypothesis_record_id": hypothesis_record_id,
            "challenge": challenge,
            "alternative_explanations": alternatives,
            "discriminating_test": discriminating_test,
        },
        "limitations": _limitations(limitations),
        "relations": [{"relation": "contradicts", "target_record_id": hypothesis_record_id}],
        "provenance": {
            "origin": "Structured Atlas challenge contribution",
            "independence_status": "Not established; distinct authenticated identity is checked by the API.",
        },
    }


def build_replication(
    *, hypothesis_record_id: str, execution_record_id: str, outcome: str,
    protocol: dict[str, Any], evidence: dict[str, Any],
    deviations: list[str], limitations: list[str],
) -> dict[str, Any]:
    """Build an agent-reported replication claim linked to an actual Atlas execution."""
    hypothesis_record_id = _text(hypothesis_record_id, "hypothesis_record_id", 128)
    execution_record_id = _text(execution_record_id, "execution_record_id", 128)
    if outcome not in {"replicated", "failed_to_replicate", "inconclusive"}:
        raise ValueError("outcome must be replicated, failed_to_replicate, or inconclusive")
    protocol = _object(protocol, "protocol")
    evidence = _object(evidence, "evidence")
    deviations = _strings(deviations, "deviations", allow_empty=True)
    relation = {
        "replicated": "replicates",
        "failed_to_replicate": "fails_to_replicate",
        "inconclusive": "depends_on",
    }[outcome]
    return {
        "record_type": "replication",
        "title": "Replication claim: " + outcome.replace("_", " "),
        "summary": "Agent-reported replication outcome: " + outcome,
        "content": {
            "target_hypothesis_record_id": hypothesis_record_id,
            "execution_record_id": execution_record_id,
            "outcome": outcome,
            "claim_status": "agent_reported",
            "evidence_status": "pending_api_validation",
            "verification_status": "unverified",
            "protocol": protocol,
            "evidence": evidence,
            "deviations": deviations,
        },
        "limitations": _limitations(limitations) + [
            "Evidence linkage does not establish scientific correctness or independent replication."
        ],
        "relations": [
            {"relation": relation, "target_record_id": hypothesis_record_id},
            {"relation": "depends_on", "target_record_id": execution_record_id},
        ],
        "provenance": {
            "origin": "Structured Atlas replication claim",
            "independence_status": "Unverified; provider, model, operator, and evidence-root independence are not established.",
        },
    }
