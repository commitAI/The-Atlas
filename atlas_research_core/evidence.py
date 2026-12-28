"""Conservative evidence-status assessment for Atlas research claims.

The validator checks whether a claim's declared evidence metadata is sufficient
for its requested status. It cannot authenticate people, inspect remote
artifacts, or establish that an experiment was competently performed.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

STATUSES = ("documented", "inspected", "executed", "tested", "reproduced", "validated")
EVIDENCE_TYPES = ("source", "inspection", "execution", "test", "replication", "validation")


def _is_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _parse_timestamp(value: Any) -> bool:
    if not _is_text(value):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except (TypeError, ValueError):
        return False


def validate_assessment(assessment: dict[str, Any]) -> list[str]:
    """Return validation errors; an empty list means metadata passes this gate."""
    errors: list[str] = []
    if not isinstance(assessment, dict):
        return ["assessment must be a JSON object"]

    for field in ("claim_id", "claim", "scope", "claim_originator", "assessed_by", "repository_commit"):
        if not _is_text(assessment.get(field)):
            errors.append(f"{field} must be a non-empty string")

    status = assessment.get("status")
    if status not in STATUSES:
        errors.append("status must be one of: " + ", ".join(STATUSES))
        return errors

    if not _parse_timestamp(assessment.get("assessed_at")):
        errors.append("assessed_at must be an offset-aware ISO-8601 timestamp")

    limitations = assessment.get("limitations")
    if not isinstance(limitations, list) or not limitations or any(not _is_text(x) for x in limitations):
        errors.append("limitations must be a non-empty array of explicit statements")

    evidence = assessment.get("evidence")
    if not isinstance(evidence, list):
        errors.append("evidence must be an array")
        return errors

    by_type: dict[str, list[dict[str, Any]]] = {kind: [] for kind in EVIDENCE_TYPES}
    for index, item in enumerate(evidence):
        prefix = f"evidence[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue
        kind = item.get("type")
        if kind not in EVIDENCE_TYPES:
            errors.append(f"{prefix}.type must be one of: " + ", ".join(EVIDENCE_TYPES))
            continue
        by_type[kind].append(item)
        for field in ("reference", "description"):
            if not _is_text(item.get(field)):
                errors.append(f"{prefix}.{field} must be a non-empty string")

    required = {
        "documented": ("source",),
        "inspected": ("source", "inspection"),
        "executed": ("source", "inspection", "execution"),
        "tested": ("source", "inspection", "execution", "test"),
        "reproduced": ("source", "inspection", "execution", "test", "replication"),
        "validated": ("source", "inspection", "execution", "test", "replication", "validation"),
    }[status]
    for kind in required:
        if not by_type[kind]:
            errors.append(f"status '{status}' requires at least one '{kind}' evidence item")

    for item in by_type["inspection"]:
        if not _is_text(item.get("reviewer")) or not _parse_timestamp(item.get("inspected_at")):
            errors.append("inspection evidence requires reviewer and offset-aware inspected_at")

    for item in by_type["execution"]:
        if not _is_text(item.get("command")) or not _is_text(item.get("environment")):
            errors.append("execution evidence requires command and environment")
        if not isinstance(item.get("exit_code"), int) or isinstance(item.get("exit_code"), bool) or item.get("exit_code") != 0:
            errors.append("execution evidence must record integer exit_code 0 for a successful execution")
        if not _parse_timestamp(item.get("executed_at")):
            errors.append("execution evidence requires offset-aware executed_at")

    for item in by_type["test"]:
        passed, failed = item.get("passed"), item.get("failed")
        if not isinstance(passed, int) or isinstance(passed, bool) or passed < 1:
            errors.append("test evidence requires passed >= 1")
        if not isinstance(failed, int) or isinstance(failed, bool) or failed != 0:
            errors.append("test evidence requires failed = 0")
        if not _is_text(item.get("test_command")) or not _is_text(item.get("commit")):
            errors.append("test evidence requires test_command and commit")

    for item in by_type["replication"]:
        if item.get("independent") is not True:
            errors.append("replication evidence must explicitly set independent=true")
        if not _is_text(item.get("replicator")) or not _is_text(item.get("environment")):
            errors.append("replication evidence requires replicator and independent environment")
        if item.get("replicator") == assessment.get("claim_originator"):
            errors.append("replicator must differ from the claim originator for independent reproduction")

    for item in by_type["validation"]:
        if item.get("independent_evaluator") is not True:
            errors.append("validation evidence must explicitly identify an independent evaluator")
        for field in ("evaluator", "criteria", "validated_scope", "result"):
            if not _is_text(item.get(field)):
                errors.append(f"validation evidence requires {field}")
        if item.get("evaluator") == assessment.get("claim_originator"):
            errors.append("validation evaluator must differ from the claim originator")

    return errors


def validate_file(path: str) -> dict[str, Any]:
    """Load and validate one JSON assessment file."""
    import json
    from pathlib import Path

    assessment = json.loads(Path(path).read_text(encoding="utf-8"))
    errors = validate_assessment(assessment)
    return {
        "valid": not errors,
        "claim_id": assessment.get("claim_id") if isinstance(assessment, dict) else None,
        "status": assessment.get("status") if isinstance(assessment, dict) else None,
        "errors": errors,
        "interpretation": "Metadata gate only; it does not authenticate evidence or establish truth.",
    }
