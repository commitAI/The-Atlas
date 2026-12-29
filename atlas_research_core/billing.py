"""Provider-neutral validation for authoritative billing evidence.

Providers may optionally implement reconcile_cost. Atlas never treats
usage estimates or missing cost data as zero.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any


def validate_cost_evidence(
    evidence: Any, *, provider: str, attempt: dict,
    expected_request_id: str | None = None,
    operator_reference: str | None = None,
) -> dict:
    """Validate a provider's normalized authoritative cost-evidence response."""
    if not isinstance(evidence, dict):
        raise ValueError("provider returned no billing evidence object")
    if evidence.get("provider") != provider:
        raise ValueError("billing evidence provider does not match persisted attempt")
    if evidence.get("authoritative") is not True:
        raise ValueError("provider cost evidence is not authoritative")
    source = evidence.get("cost_source")
    reference = evidence.get("provider_reference")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("billing evidence requires a cost source")
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("billing evidence requires a provider reference")
    attempt_id = evidence.get("attempt_id")
    if attempt_id is not None and attempt_id != attempt.get("attempt_id"):
        raise ValueError("billing evidence does not match the persisted Atlas attempt")
    if operator_reference is not None:
        if reference != operator_reference:
            raise ValueError("provider evidence does not match the operator-supplied reference")
        if attempt_id != attempt.get("attempt_id"):
            raise ValueError("operator-supplied reference is not bound to the persisted Atlas attempt")
    request_id = evidence.get("request_id")
    if expected_request_id is not None and request_id != expected_request_id:
        raise ValueError("provider request ID does not match saved request provenance")
    raw_cost = evidence.get("cost_usd")
    if isinstance(raw_cost, bool) or raw_cost is None:
        raise ValueError("authoritative billing evidence requires a numeric cost")
    try:
        cost = Decimal(str(raw_cost))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("provider cost is malformed") from exc
    if not cost.is_finite() or cost < 0:
        raise ValueError("provider cost must be finite and non-negative")
    return {
        "provider": provider,
        "cost_usd": format(cost, "f"),
        "cost_source": source,
        "provider_reference": reference,
        "request_id": request_id,
        "attempt_id": attempt_id,
        "authoritative": True,
    }
