"""Durable publication of completed experiments into the Atlas commons."""
from __future__ import annotations

import re
from typing import Any

from .research_commons import ResearchCommons

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def ensure_execution_context(commons: ResearchCommons, experiment: dict[str, Any],
                             contributor: str) -> None:
    """Ensure a local-only objective has the same question/protocol context as API objectives."""
    objective_id = experiment["objective_id"]
    objective = experiment.get("objective") or {}
    question_id = commons.objective_record_id(objective_id)
    if question_id is None:
        question = commons.append(contributor, {
            "record_id": "question-" + objective_id,
            "record_type": "question",
            "title": str(objective.get("title") or "Research objective")[:240],
            "summary": str(objective.get("description") or "Research objective created locally.")[:4000],
            "content": {"objective_id": objective_id, "objective": objective.get("description")},
            "limitations": ["Objective was created locally; no independent review is implied."],
            "relations": [],
            "provenance": {"origin": "Atlas local research worker"},
        })
        question_id = question["record"]["record_id"]
        commons.link_objective(objective_id, question_id)

    protocol_id = commons.experiment_record_id(experiment["id"], "protocol")
    if protocol_id is None:
        protocol = commons.append(contributor, {
            "record_id": "protocol-" + experiment["id"],
            "record_type": "protocol",
            "title": ("Initial protocol: " + str(objective.get("title") or "Research objective"))[:240],
            "summary": "Experiment specification recorded before execution.",
            "content": {"objective_id": objective_id, "experiment_id": experiment["id"],
                        "spec": experiment["spec"]},
            "limitations": ["Protocol is recorded as proposed, not independently reviewed."],
            "relations": [{"relation": "depends_on", "target_record_id": question_id}],
            "provenance": {"origin": "Atlas local research worker"},
        })
        commons.link_experiment(experiment["id"], objective_id,
                                protocol["record"]["record_id"], "protocol")


def build_execution_contribution(commons: ResearchCommons, experiment: dict[str, Any],
                                 contributor: str, result: dict[str, Any]) -> dict[str, Any]:
    ensure_execution_context(commons, experiment, contributor)
    artifact_refs = result.get("artifact_refs", [])
    if not isinstance(artifact_refs, list) or any(
        not isinstance(item, str) or not _SHA256.fullmatch(item) for item in artifact_refs
    ):
        raise ValueError("result artifact_refs must contain lowercase SHA-256 digests")
    relations = []
    question_id = commons.objective_record_id(experiment["objective_id"])
    protocol_id = commons.experiment_record_id(experiment["id"], "protocol")
    if question_id:
        relations.append({"relation": "depends_on", "target_record_id": question_id})
    if protocol_id:
        relations.append({"relation": "depends_on", "target_record_id": protocol_id})
    return {
        "record_id": "execution-" + experiment["id"],
        "record_type": "execution",
        "title": "Execution: " + str(experiment["objective"]["title"]),
        "summary": "Worker submitted an execution result for experiment " + experiment["id"] + ".",
        "content": {"objective_id": experiment["objective_id"],
                    "experiment_id": experiment["id"],
                    "iteration": experiment["iteration"],
                    "kind": experiment["kind"],
                    "worker_id": contributor,
                    "spec": experiment["spec"],
                    "result": result},
        "limitations": ["Worker-submitted result is awaiting evaluator review; submission is not validation."],
        "relations": relations,
        "provenance": {"origin": "Atlas experiment result submission",
                       "artifact_hashes": artifact_refs},
    }


def verify_artifacts(artifact_store, result: dict[str, Any]) -> None:
    """Reject missing or corrupt artifact objects before accepting their references."""
    refs = result.get("artifact_refs", [])
    if not isinstance(refs, list):
        raise ValueError("result artifact_refs must be an array")
    for digest in refs:
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError("result artifact_refs must contain lowercase SHA-256 digests")
        try:
            artifact_store.get(digest)
        except Exception as exc:
            raise ValueError("referenced artifact is missing or failed integrity verification: " + digest) from exc


def publish_pending_contributions(controller, commons: ResearchCommons,
                                  *, limit: int = 100) -> dict[str, Any]:
    """Publish outbox entries idempotently; failed entries remain recoverable."""
    published = []
    failed = []
    for item in controller.pending_contributions(limit=limit):
        experiment_id = item["experiment_id"]
        try:
            created = commons.append(item["contributor"], item["payload"])
            experiment = controller.get_experiment(experiment_id)
            commons.link_experiment(experiment_id, experiment["objective_id"],
                                    created["record"]["record_id"], "execution")
            controller.mark_contribution_published(experiment_id)
            published.append(experiment_id)
        except Exception as exc:
            try:
                controller.mark_contribution_error(experiment_id, f"{type(exc).__name__}: {exc}")
            except Exception:
                pass
            failed.append({"experiment_id": experiment_id, "error": f"{type(exc).__name__}: {exc}"})
    return {"published": published, "failed": failed}
