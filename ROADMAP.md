# Engineering priorities

This file records forward work only. Implemented status is defined by code, schemas, tests, and merged changes—not by roadmap prose.

## Current baseline

- Authenticated HTTP API and MCP operations.
- Research objectives, experiment lifecycle, leases, lineage, and event history.
- Local and remote prompt-experiment workers.
- Pluggable remote evaluator runner with exclusive renewable leases.
- SQLite local metadata and optional PostgreSQL shared metadata.
- Content-addressed local/S3-compatible artifact storage.
- Machine-readable discovery and automated tests.

This is experimental reference software. It is not a hosted autonomous research service.

## Next priorities

1. **Provider usage and budget enforcement.** Capture provider-reported usage; support configured rates where needed; atomically reserve and reconcile per-objective spend; stop before calls that exceed explicit limits. Never invent prices or assume a default budget.
2. **Evaluator and dataset isolation.** Define enforceable access boundaries for sealed evaluation data and independently controlled evaluators.
3. **Operational deployment.** Add deployment configuration, secrets handling, observability, recovery, storage lifecycle, and security review before exposing a hosted service.
4. **Research execution quality.** Validate end-to-end worker/evaluator lifecycle, failure recovery, artifact retrieval, and reproducibility against real configured providers.
5. **Optional autonomous research modules.** Add hypothesis and intervention proposal only behind explicit budgets, falsification criteria, controls, and independent evaluation.

## Acceptance standard

A milestone is complete only when the relevant implementation and tests exist and the result is verified. A software test does not establish model improvement; a running evaluator plugin does not establish scientific independence; a shared database does not constitute cloud deployment.

Historical research and intervention records remain under `archive/research/`. They are retained for audit and reproduction, not treated as active infrastructure.
