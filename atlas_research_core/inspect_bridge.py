"""Bounded adapter from the frozen Atlas schedule to an Inspect AI dataset.

This module deliberately does not execute models or replace the historical runner.
Inspect is imported lazily so the core package remains dependency-free.
"""
import hashlib
import json
import random

from .runner import CONDITIONS, build_prompt, digest, load_bank


def build_inspect_dataset(task_bank_path, atlas_text, control_text, alternative_text, *, seed=417, replicates=1):
    """Compile the existing four-condition schedule into Inspect Samples.

    Returns (dataset, manifest). Targets and condition metadata are internal
    evaluation data and MUST NOT be used as a blinded export.
    """
    if isinstance(replicates, bool) or not isinstance(replicates, int) or replicates < 1:
        raise ValueError("replicates must be an integer >= 1")
    bank = load_bank(task_bank_path)
    schedule = [(replicate, task, frame, condition)
                for replicate in range(replicates)
                for task in bank["tasks"] for frame in task["frames"]
                for condition in CONDITIONS]
    random.Random(seed).shuffle(schedule)
    from inspect_ai.dataset import MemoryDataset, Sample
    samples, schedule_record = [], []
    for order_index, (replicate, task, frame, condition) in enumerate(schedule):
        prompt = build_prompt(task, frame, condition, atlas_text, control_text, alternative_text)
        identity = {"replicate": replicate, "task_id": task["task_id"],
                    "frame_id": frame["frame_id"], "condition": condition}
        sample_id = hashlib.sha256(json.dumps(identity, sort_keys=True,
            separators=(",", ":")).encode("utf-8")).hexdigest()
        metadata = {**identity, "category": task.get("category", "unspecified"),
                    "order_index": order_index, "prompt_sha256": digest(prompt)}
        samples.append(Sample(id=sample_id, input=prompt,
                              target=task["gold_verdict"], metadata=metadata))
        schedule_record.append({**identity, "order_index": order_index})
    manifest = {"seed": seed, "replicates": replicates, "sample_count": len(samples),
        "conditions": list(CONDITIONS), "schedule_sha256": digest(schedule_record),
        "prompt_sha256_by_sample": [s.metadata["prompt_sha256"] for s in samples],
        "sample_ids": [s.id for s in samples], "execution_performed": False,
        "warning": "Internal dataset contains targets and condition metadata; raw samples/logs are not blinded artifacts."}
    return MemoryDataset(samples=samples), manifest
