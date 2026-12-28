# The Atlas Reasoning Lab

The Reasoning Lab is a local browser application for inspecting explicit reasoning artifacts. It is model- and provider-neutral: model identity is optional provenance metadata, not an evaluation category.

## Start

```bash
python -m pip install -e .
atlas-reasoning-lab
```

Open http://127.0.0.1:8766. The default database is `atlas_reasoning.sqlite`. Use `--db PATH` to select another database. The server binds to localhost by default; do not expose it directly to an untrusted network.

## Reasoning artifact

Submit a JSON object with:

- `sources`: source records with stable IDs and optional kind/locator metadata.
- `premises`: statements grounded in source IDs.
- `steps`: explicit inference steps with `depends_on` node IDs, optional source references, and optional confidence values.
- `conclusion_id`: the premise or step representing the conclusion.
- `task_id`: a shared task identifier for comparing two attempts.
- `model`: optional provider/name/version metadata.

Example:

```json
{
  "trace_id": "attempt-001",
  "task_id": "logic-task-01",
  "model": {"provider": "optional", "name": "optional", "version": "optional"},
  "sources": [{"id": "s1", "kind": "document", "locator": "page 2"}],
  "premises": [{"id": "p1", "text": "All squares are rectangles.", "source_refs": ["s1"]}],
  "steps": [
    {"id": "i1", "text": "Shape A is a rectangle.", "depends_on": ["p1"], "source_refs": []},
    {"id": "c1", "text": "Therefore the claim follows.", "depends_on": ["i1"], "source_refs": []}
  ],
  "conclusion_id": "c1"
}
```

Optional step fields `proposition_key` and `polarity` (either `affirmed` or `denied`) allow the analyzer to flag explicitly declared conflicts. It does not infer semantic equivalence between arbitrary sentences.

## What the analyzer reports

- Missing source references and dangling dependencies.
- Cycles in the declared dependency graph.
- Nodes that have no declared grounding or dependency.
- Premises and steps not connected to the declared conclusion.
- Source/premise coverage and dependency depth.
- Explicit proposition conflicts when a shared key is marked with opposite polarities.
- Side-by-side structural differences between two traces for the same task.

The app persists submitted artifacts and reports in SQLite. API endpoints are `POST /api/traces`, `GET /api/traces`, `GET /api/traces/{id}`, `POST /api/compare`, and `GET /api/health`.

## Scientific limits

This is an inspectable structural-analysis baseline, not an oracle for reasoning quality. It does not prove that cited sources are true, that an inference is semantically valid, that a confidence value is calibrated, or that a trace faithfully represents hidden internal model computation. A structurally complete trace may still be wrong. A structurally incomplete trace may omit valid implicit knowledge.

The next substantive research layer is semantic evaluation of individual inference steps against their cited evidence, using independently validated evaluators and preserving disagreement—not a universal opaque score. The structural report is deliberately transparent and does not rank models.
