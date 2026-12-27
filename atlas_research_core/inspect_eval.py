"""Execute Atlas's frozen four-condition dataset with Inspect AI.

Inspect owns inference, retries/logging, and scoring orchestration. Atlas owns
prompt construction, schedule identity, and the condition/task metadata.
"""
import json
from pathlib import Path

from .inspect_bridge import build_inspect_dataset


def parse_verdict(completion):
    """Return a valid Atlas verdict, or None for malformed model output."""
    if not isinstance(completion, str):
        return None
    try:
        value = json.loads(completion)
    except (TypeError, ValueError):
        return None
    if not isinstance(value, dict):
        return None
    verdict = value.get("verdict")
    return verdict if verdict in ("supported", "contradicted", "unknown") else None


def atlas_verdict_scorer():
    """Inspect scorer using Atlas's exact three-way categorical target."""
    from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer

    @scorer(metrics=[accuracy()])
    def score_verdict():
        async def score(state, target):
            predicted = parse_verdict(state.output.completion)
            expected = target.text
            correct = predicted is not None and predicted == expected
            return Score(
                value=CORRECT if correct else INCORRECT,
                answer=predicted or "invalid",
                explanation=(
                    f"predicted={predicted!r}; expected={expected!r}"
                    if predicted is not None
                    else "Model output was not a valid Atlas verdict JSON object."
                ),
            )
        return score

    return score_verdict()


def build_inspect_task(task_bank_path, atlas_text, control_text, alternative_text,
                       *, seed=417, replicates=1):
    """Build an Inspect Task and its Atlas schedule manifest."""
    from inspect_ai import Task
    from inspect_ai.solver import generate

    dataset, manifest = build_inspect_dataset(
        task_bank_path, atlas_text, control_text, alternative_text,
        seed=seed, replicates=replicates,
    )
    task = Task(
        dataset=dataset,
        solver=generate(),
        scorer=atlas_verdict_scorer(),
    )
    return task, manifest


def run_inspect(task, *, model, log_dir, manifest, manifest_path):
    """Run one sequential Inspect evaluation and persist the schedule manifest."""
    from inspect_ai import eval as inspect_eval

    destination = Path(manifest_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    logs = inspect_eval(
        task,
        model=model,
        log_dir=log_dir,
        max_connections=1,
    )
    return logs
