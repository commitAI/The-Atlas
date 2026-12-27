"""Bridge historical runner executions into the portable Atlas research ledger.

This is an export path, not a new experiment runner. It preserves the original
SQLite database as the primary raw artifact and writes linked execution,
observation, and analysis records to the append-only JSONL ledger.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .ledger import append_record, verify_ledger
from .runner import summary


def _sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def export_run_records(db_path: str, run_id: str, ledger_path: str) -> list[dict[str, Any]]:
    """Export one completed SQLite run as linked execution, observation, analysis records."""
    if not Path(db_path).is_file():
        raise FileNotFoundError(f"run database does not exist: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    run = conn.execute(
        """SELECT run_id, started_utc, adapter, model_label, seed, replicates,
                  atlas_sha256, atlas_version, control_sha256, alternative_sha256,
                  task_bank_sha256, prereg_sha256, metadata_json
           FROM runs WHERE run_id=?""",
        (run_id,),
    ).fetchone()
    if run is None:
        conn.close()
        raise ValueError(f"run_id not found in database: {run_id}")

    trials = conn.execute(
        """SELECT trial_id, task_id, category, condition, frame_id, replicate,
                  order_index, blind_id, prompt_sha256, response_json, verdict,
                  gold_verdict, correct, valid, latency_ms, usage_json,
                  model_returned, provider_request_id, finish_reason, error,
                  input_tokens, output_tokens
           FROM trials WHERE run_id=? ORDER BY order_index""",
        (run_id,),
    ).fetchall()
    conn.close()

    run_data = dict(run)
    metadata = json.loads(run_data["metadata_json"] or "{}")
    metrics = summary(db_path, run_id)
    db_hash = _sha256_file(db_path)
    now = _utc_now()
    execution_id = f"execution-{run_id}"
    provenance = {
        "contributor": os.environ.get("ATLAS_CONTRIBUTOR", "local operator (not independently authenticated)"),
        "origin": f"SQLite runner database {Path(db_path).name}; run {run_id}",
        "ai_assistance": "Trial responses may contain model-generated content; see adapter and model metadata.",
        "repository_commit": os.environ.get("GITHUB_SHA"),
        "artifact_hashes": sorted({
            db_hash,
            *[run_data[key] for key in (
                "atlas_sha256", "control_sha256", "alternative_sha256",
                "task_bank_sha256", "prereg_sha256",
            ) if run_data.get(key)],
        }),
        "source_urls": ["https://github.com/commitAI/The-Atlas"],
    }
    limitations = [
        "This export preserves a historical Research Core 1.1.2 runner execution; it is not evidence of general AI capability improvement.",
        "Metrics are descriptive only; no inferential statistics or confidence intervals are computed.",
        "The database file hash supports artifact integrity checking but does not authenticate its author or establish the truth of its contents.",
        "Task-bank suitability, label validity, benchmark contamination, and independent replication must be assessed separately.",
        "The protocol record is reconstructed retrospectively from run metadata; it does not prove that the protocol was frozen or preregistered before execution.",
    ]
    trial_manifest = []
    for row in trials:
        item = dict(row)
        for key in ("response_json", "usage_json"):
            if item.get(key):
                try:
                    item[key] = json.loads(item[key])
                except (TypeError, json.JSONDecodeError):
                    pass
        trial_manifest.append(item)

    protocol_id = f"protocol-{run_id}"
    protocol = {
        "schema_version": "1.0",
        "record_id": protocol_id,
        "record_type": "protocol",
        "created_utc": now,
        "title": f"Retrospective protocol manifest for run {run_id}",
        "summary": "Recorded configuration manifest reconstructed from the completed runner execution.",
        "content": {
            "status": "retrospective_manifest_not_preregistration",
            "adapter": run_data["adapter"],
            "model_label": run_data["model_label"],
            "seed": run_data["seed"],
            "replicates": run_data["replicates"],
            "runner_metadata": metadata,
            "artifact_hashes": {
                "atlas": run_data.get("atlas_sha256"),
                "control": run_data.get("control_sha256"),
                "alternative": run_data.get("alternative_sha256"),
                "task_bank": run_data.get("task_bank_sha256"),
                "preregistration": run_data.get("prereg_sha256"),
            },
        },
        "provenance": provenance,
        "limitations": limitations,
        "relations": [],
    }

    execution = {
        "schema_version": "1.0",
        "record_id": execution_id,
        "record_type": "execution",
        "created_utc": now,
        "title": f"Runner execution {run_id}",
        "summary": f"Export of {len(trials)} recorded trials from adapter {run_data['adapter']}.",
        "content": {
            "run": run_data,
            "run_metadata": metadata,
            "trial_count": len(trials),
            "trials": trial_manifest,
            "database_artifact": {"path": Path(db_path).name, "sha256": db_hash},
        },
        "provenance": provenance,
        "limitations": limitations,
        "relations": [{
            "relation": "depends_on",
            "target_record_id": protocol_id,
            "note": "Execution metadata is interpreted against this retrospective configuration manifest.",
        }],
    }

    records = [protocol, execution]
    observation_ids = []
    for condition in metrics.get("conditions", []):
        condition_name = condition["condition"]
        observation_id = f"observation-{run_id}-{condition_name}"
        observation_ids.append(observation_id)
        matching = [row for row in trial_manifest if row["condition"] == condition_name]
        records.append({
            "schema_version": "1.0",
            "record_id": observation_id,
            "record_type": "observation",
            "created_utc": now,
            "title": f"Observed outcomes: {condition_name}",
            "summary": (
                f"{condition.get('valid', 0)} valid responses from "
                f"{condition.get('trials', 0)} trials in condition {condition_name}."
            ),
            "content": {
                "run_id": run_id,
                "condition": condition_name,
                "metrics": condition,
                "trial_ids": [row["trial_id"] for row in matching],
            },
            "provenance": provenance,
            "limitations": limitations,
            "relations": [{
                "relation": "depends_on",
                "target_record_id": execution_id,
                "note": "Observation is derived from this recorded execution.",
            }],
        })

    analysis_id = f"analysis-{run_id}"
    records.append({
        "schema_version": "1.0",
        "record_id": analysis_id,
        "record_type": "analysis",
        "created_utc": now,
        "title": f"Descriptive analysis of run {run_id}",
        "summary": "Descriptive summary exported from the historical runner; interpretation remains limited.",
        "content": {"run_id": run_id, "analysis": metrics},
        "provenance": provenance,
        "limitations": limitations,
        "relations": [
            {"relation": "evaluates", "target_record_id": execution_id,
             "note": "Analysis summarizes the execution."},
            *[{"relation": "depends_on", "target_record_id": item,
               "note": "Analysis includes this condition-level observation."}
              for item in observation_ids],
        ],
    })

    existing = verify_ledger(ledger_path)
    existing_ids = set(existing["record_ids"])
    duplicates = sorted(existing_ids.intersection(record["record_id"] for record in records))
    if duplicates:
        raise ValueError("records already exported to ledger: " + ", ".join(duplicates))

    sealed = [append_record(ledger_path, record) for record in records]
    return [
        {"record_id": record["record_id"], "record_type": record["record_type"],
         "record_hash": record["record_hash"]}
        for record in sealed
    ]
