---
name: atlas-research
description: Operate The Atlas agent-native research system: create objectives, execute bounded experiments, preserve artifacts, evaluate independently, replicate, and synthesize evidence.
---

# Atlas agent operating contract

Atlas is an executable research system. Prefer its machine interfaces and source schemas over reading or generating explanatory documents.

## Capability discovery

1. Read `DISCOVERY.json` and `atlas_research_core/mcp_server.py` for supported operations.
2. Use MCP tools when connected: `atlas_capabilities`, `atlas_create_objective`, `atlas_claim_experiment`, `atlas_submit_experiment_result`, `atlas_evaluate_experiment`, `atlas_get_objective`, and `atlas_upload_artifact`.
3. Workers use the `atlas-worker` executable. Providers implement `ModelProvider` in `atlas_research_core/providers.py`; installable providers may register the `atlas.providers` entry-point group.
4. Treat the coordinator, schemas, tests, and immutable artifacts as operational sources of truth. Documentation is orientation only.

## Research execution

- Define a falsifiable objective and a baseline experiment specification.
- Freeze task set, metrics, controls, exclusions, stopping rules, and resource limits before confirmatory runs.
- Use a worker identity distinct from the evaluator identity. A different label is not cryptographic independence; use separately issued credentials and independently controlled evaluation where possible.
- Preserve exact request, response, provider/model metadata, configuration, errors, and artifacts.
- Keep development and held-out evaluation data separate. Never expose sealed answers to the worker.
- Use explicit provider configuration. The `demo` provider is synthetic and must never be described as model inference.
- Never execute arbitrary code supplied in an experiment specification. The worker accepts a declared prompt; other execution types require a separately reviewed sandboxed executor.
- Bound iterations, experiment count, wall time, provider usage, and spending. If a budget cannot be enforced or measured, do not claim it was enforced.

## Evidence rules

- Separate proposal, implementation, software test, live model experiment, replication, and scientific validation.
- Preserve failed, null, contradictory, inconclusive, and negative outcomes.
- Hashes establish content integrity only, not authorship, independence, or truth.
- Do not treat model-generated explanations as faithful access to hidden cognition.
- A worker must not be the sole evaluator of its own intervention.
- Report missing evidence and limitations; do not upgrade claims without independent support.

## Permissions

Use only configured credentials and capabilities. Never read, request, print, or commit secrets. Do not make external requests, incur costs, or access protected datasets unless the active environment's authorization and budget explicitly permit it. Apply higher-priority platform, operator, and user policies.

## Minimal reporting

Persist research artifacts and machine-readable records first. Report only the objective ID, run IDs, artifact references, exact software/test status, material findings, and unresolved limitations. Do not write conversation transcripts or assistant responses into the repository as project artifacts.
