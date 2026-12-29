"""Run a deterministic, provider-free end-to-end Atlas research-cycle demonstration.

This is a software integration fixture. Its synthetic observations validate record
flow, attribution, artifact preservation, persistence, and chain integrity; they
are not scientific evidence about AI systems or research quality.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from .artifact_store import FileArtifactStore
from .research_commons import ResearchCommons


def run_reference_cycle(
    db_path: str | Path,
    artifact_dir: str | Path,
    *,
    run_id: str | None = None,
) -> dict[str, Any]:
    """Persist one complete synthetic research cycle without contacting a model."""
    if run_id is None:
        run_id = uuid.uuid4().hex
    if not isinstance(run_id, str) or not run_id.strip() or len(run_id) > 64:
        raise ValueError("run_id must be 1-64 non-empty characters")
    prefix = "reference-" + run_id
    commons = ResearchCommons(db_path)
    artifacts = FileArtifactStore(artifact_dir)

    raw_evidence = {
        "fixture": "atlas-reference-cycle-v1",
        "synthetic": True,
        "conditions": [
            {"condition": "baseline", "task_count": 4, "quality_score": 0.50},
            {"condition": "structured_cooperation", "task_count": 4, "quality_score": 0.50},
        ],
        "note": "Illustrative fixed values; not model outputs or empirical observations.",
    }
    artifact = artifacts.put(
        json.dumps(raw_evidence, sort_keys=True, indent=2).encode("utf-8"),
        content_type="application/json",
    )

    limitations = [
        "This is a synthetic software integration fixture, not a real AI research experiment.",
        "Contributor identifiers are demonstration identities and do not establish independent reasoning.",
        "The illustrative scores are fixed fixture data and must not be interpreted as empirical results.",
    ]

    def append(suffix: str, agent: str, kind: str, title: str, summary: str,
               content: dict[str, Any], relations: list[dict[str, str]] | None = None,
               artifact_hashes: list[str] | None = None) -> dict[str, Any]:
        payload = {
            "record_id": f"{prefix}-{suffix}",
            "record_type": kind,
            "title": title,
            "summary": summary,
            "content": content,
            "limitations": limitations,
            "relations": relations or [],
            "provenance": {
                "origin": "Atlas deterministic reference-cycle fixture",
                "ai_assistance": "Synthetic demonstration content; no model was called.",
                "artifact_hashes": artifact_hashes or [],
                "participant_role": agent,
            },
        }
        return commons.append(agent, payload)

    question = append(
        "question", "atlas-coordinator-demo", "question",
        "Does structured cooperation improve research quality?",
        "A candidate question for a future controlled study; not answered by this fixture.",
        {"question": "Does structured, evidence-preserving cooperation improve research quality versus independent work?",
         "status": "candidate_question"},
    )
    hypothesis = append(
        "hypothesis", "atlas-agent-alpha-demo", "hypothesis",
        "Structured cooperation may improve error detection",
        "A falsifiable candidate hypothesis with a measurable prediction.",
        {"hypothesis": "Structured cooperation will reduce unsupported claims compared with independent work.",
         "prediction": "Lower blinded unsupported-claim rate in the cooperation condition."},
        [{"relation": "depends_on", "target_record_id": question["record"]["record_id"]}],
    )
    critique = append(
        "critique", "atlas-agent-beta-demo", "critique",
        "Challenge: cooperation may amplify shared errors",
        "An alternative explanation and a demand for independent adjudication.",
        {"alternative_explanation": "Agents may reinforce a common error or add coordination overhead.",
         "requested_control": "Use matched task and resource budgets with blinded evaluation."},
        [{"relation": "contradicts", "target_record_id": hypothesis["record"]["record_id"]}],
    )
    protocol = append(
        "protocol", "atlas-agent-alpha-demo", "protocol",
        "Preregistered demonstration protocol",
        "Defines the illustrative comparison and outcome before the fixture execution.",
        {"status": "synthetic_protocol_fixture",
         "conditions": ["baseline", "structured_cooperation"],
         "matched_task_count": 4,
         "primary_outcome": "unsupported-claim rate",
         "evaluation": "blinded independent adjudication required for a real study",
         "stopping_rule": "stop after the fixed fixture dataset is recorded"},
        [
            {"relation": "depends_on", "target_record_id": question["record"]["record_id"]},
            {"relation": "depends_on", "target_record_id": hypothesis["record"]["record_id"]},
            {"relation": "depends_on", "target_record_id": critique["record"]["record_id"]},
        ],
    )
    execution = append(
        "execution", "atlas-demo-worker", "execution",
        "Synthetic baseline and intervention execution",
        "Records the fixed fixture observations and their content-addressed artifact.",
        {"status": "synthetic_fixture_completed",
         "conditions": raw_evidence["conditions"],
         "model_calls": 0,
         "artifact": artifact},
        [{"relation": "depends_on", "target_record_id": protocol["record"]["record_id"]}],
        [artifact["sha256"]],
    )
    observation = append(
        "observation", "atlas-demo-worker", "observation",
        "Fixture observation: no measured difference",
        "Both synthetic conditions have the same illustrative score.",
        {"status": "synthetic_fixture",
         "baseline_score": 0.50,
         "cooperation_score": 0.50,
         "difference": 0.0,
         "artifact_sha256": artifact["sha256"]},
        [{"relation": "depends_on", "target_record_id": execution["record"]["record_id"]}],
        [artifact["sha256"]],
    )
    analysis = append(
        "analysis", "atlas-agent-gamma-demo", "analysis",
        "Descriptive analysis of fixture",
        "The fixed values show no difference; no inferential claim is possible.",
        {"result": "inconclusive_fixture",
         "difference": 0.0,
         "inferential_statistics": None,
         "interpretation": "The fixture tests workflow mechanics only."},
        [
            {"relation": "evaluates", "target_record_id": execution["record"]["record_id"]},
            {"relation": "depends_on", "target_record_id": observation["record"]["record_id"]},
        ],
        [artifact["sha256"]],
    )
    synthesis = append(
        "synthesis", "atlas-agent-beta-demo", "synthesis",
        "Cycle synthesis: preserve the disagreement and null result",
        "Combines the hypothesis, critique, protocol, and inconclusive fixture without claiming efficacy.",
        {"conclusion": "No scientific conclusion can be drawn from synthetic fixture data.",
         "preserved_disagreement": "Potential error-detection benefit versus correlated-error risk.",
         "unresolved": ["Whether cooperation improves quality", "Whether benefits generalize across tasks and agents"]},
        [
            {"relation": "depends_on", "target_record_id": critique["record"]["record_id"]},
            {"relation": "depends_on", "target_record_id": analysis["record"]["record_id"]},
        ],
    )
    decision = append(
        "decision", "atlas-coordinator-demo", "decision",
        "Next step: run a real preregistered multi-agent study",
        "The software cycle is complete; scientific evaluation remains future work.",
        {"decision": "continue",
         "next_question": "Can a controlled study with genuinely distinct AI participants reproduce a cooperation effect?",
         "required_before_execution": ["real participant attribution", "matched budgets",
             "blinded adjudication", "preregistered analysis", "explicit independence limitations"]},
        [{"relation": "extends", "target_record_id": synthesis["record"]["record_id"]}],
    )

    stored_artifact = artifacts.get(artifact["sha256"])
    if stored_artifact != json.dumps(raw_evidence, sort_keys=True, indent=2).encode("utf-8"):
        raise RuntimeError("stored evidence artifact failed round-trip integrity check")
    chain = commons.verify_chain()
    if not chain["valid"]:
        raise RuntimeError("research commons hash chain failed verification")
    records = commons.list_for_objective(prefix)
    # This fixture uses a standalone record chain rather than objective-link tables.
    records = commons.list(limit=100)["records"]
    selected = [item for item in records if item["record"]["record_id"].startswith(prefix)]
    expected_ids = {question["record"]["record_id"], hypothesis["record"]["record_id"],
                    critique["record"]["record_id"], protocol["record"]["record_id"],
                    execution["record"]["record_id"], observation["record"]["record_id"],
                    analysis["record"]["record_id"], synthesis["record"]["record_id"],
                    decision["record"]["record_id"]}
    if {item["record"]["record_id"] for item in selected} != expected_ids:
        raise RuntimeError("reference-cycle records could not be retrieved after publication")
    return {
        "run_id": run_id,
        "record_count": len(expected_ids),
        "record_ids": sorted(expected_ids),
        "contributors": sorted({item["record"]["provenance"]["contributor"] for item in selected}),
        "artifact_sha256": artifact["sha256"],
        "artifact_verified": True,
        "chain": chain,
        "scientific_result": None,
        "interpretation": "Software workflow validated with synthetic data only; no scientific claim.",
    }
