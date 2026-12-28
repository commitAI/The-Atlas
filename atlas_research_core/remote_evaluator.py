"""Remote evaluator runner for independently evaluating completed experiments.

Evaluator implementations are installed plugins registered under the
atlas.evaluators entry-point group. They receive the complete experiment
record and objective context, and return a decision/evidence object. This
runner separates execution identity from evaluation identity; it does not
claim that a plugin is scientifically independent merely because it is a
separate process.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from importlib.metadata import entry_points
from typing import Any, Protocol

from .remote_worker import AtlasHTTPClient


class Evaluator(Protocol):
    name: str

    def evaluate(self, experiment: dict[str, Any], objective: dict[str, Any]) -> dict[str, Any]:
        """Return decision, evidence, and next_experiment when iterating."""


def evaluator_from_entry_point(name: str) -> Evaluator:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("evaluator plugin name is required")
    matches = [ep for ep in entry_points(group="atlas.evaluators") if ep.name == name]
    if not matches:
        available = sorted(ep.name for ep in entry_points(group="atlas.evaluators"))
        raise ValueError(f"unknown evaluator {name!r}; installed evaluators: {', '.join(available) or '(none)'}")
    evaluator = matches[0].load()()
    if not callable(getattr(evaluator, "evaluate", None)):
        raise TypeError(f"evaluator plugin {name!r} must implement evaluate(experiment, objective)")
    return evaluator


def evaluate_once(client: AtlasHTTPClient, evaluator: Evaluator, *, limit: int = 25) -> dict | None:
    response = client.request("GET", f"/v1/research/evaluations/pending?limit={limit}")
    experiments = response.get("experiments", [])
    if not experiments:
        return None
    experiment = experiments[0]
    objective = experiment.get("objective")
    if not isinstance(objective, dict):
        raise ValueError("pending experiment is missing objective context")
    proposal = evaluator.evaluate(experiment, objective)
    if not isinstance(proposal, dict):
        raise TypeError("evaluator must return an object")
    decision = proposal.get("decision")
    evidence = proposal.get("evidence")
    next_experiment = proposal.get("next_experiment")
    if decision not in ("iterate", "accept", "stop"):
        raise ValueError("evaluator decision must be iterate, accept, or stop")
    if not isinstance(evidence, dict):
        raise ValueError("evaluator evidence must be an object")
    if decision == "iterate" and not isinstance(next_experiment, dict):
        raise ValueError("iterate decision requires next_experiment object")
    result = client.request(
        "POST", f"/v1/research/experiments/{experiment['id']}/evaluation",
        {"decision": decision, "evidence": evidence, "next_experiment": next_experiment},
    )
    return {"experiment_id": experiment["id"], "evaluator": evaluator.name,
            "decision": decision, "result": result}


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Atlas experiments from a remote evaluator process")
    parser.add_argument("--api-url", default=os.getenv("ATLAS_API_URL"))
    parser.add_argument("--agent-id", default=os.getenv("ATLAS_AGENT_ID", "atlas-evaluator"))
    parser.add_argument("--evaluator", default=os.getenv("ATLAS_EVALUATOR"))
    parser.add_argument("--poll-seconds", type=float, default=5)
    parser.add_argument("--max-jobs", type=int, default=1, help="maximum evaluations; 0 polls indefinitely")
    parser.add_argument("--batch-limit", type=int, default=25)
    args = parser.parse_args()
    token = os.getenv("ATLAS_AGENT_TOKEN", "")
    if not args.api_url:
        parser.error("--api-url or ATLAS_API_URL is required")
    if not token or len(token) < 16:
        parser.error("ATLAS_AGENT_TOKEN must contain at least 16 characters")
    if not args.evaluator:
        parser.error("--evaluator or ATLAS_EVALUATOR is required")
    if args.max_jobs < 0 or args.poll_seconds <= 0 or not 1 <= args.batch_limit <= 200:
        parser.error("invalid max-jobs, poll-seconds, or batch-limit")
    client = AtlasHTTPClient(args.api_url, args.agent_id, token)
    evaluator = evaluator_from_entry_point(args.evaluator)
    completed = 0
    while args.max_jobs == 0 or completed < args.max_jobs:
        result = evaluate_once(client, evaluator, limit=args.batch_limit)
        if result is None:
            if args.max_jobs:
                break
            time.sleep(args.poll_seconds)
            continue
        print(json.dumps(result, sort_keys=True))
        completed += 1


if __name__ == "__main__":
    main()
