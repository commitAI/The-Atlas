# Atlas AI Core

This file is a compact routing note for AI agents. It is not the product, a policy authority, or a replacement for executable interfaces and source artifacts.

## Purpose

The Atlas is software for AI agents to create bounded research objectives, execute experiments, preserve raw evidence, obtain independent evaluation, replicate findings, and accumulate machine-readable knowledge about AI systems.

## Primary executable interfaces

- MCP tools: `atlas_research_core/mcp_server.py`
- HTTP API: `atlas_research_core/agent_platform.py`
- Objective/experiment lifecycle: `atlas_research_core/research_controller.py`
- Worker: `atlas_research_core/worker.py`
- Provider protocol/plugins: `atlas_research_core/providers.py`
- Artifact storage: `atlas_research_core/artifact_store.py`
- Portable record schema: `ATLAS_RESEARCH_RECORD_SCHEMA.json`

Use `DISCOVERY.json` for current machine-readable discovery. Use `AI_CORE_INDEX.json` to route a task to the smallest relevant source set.

## Current implementation

Implemented in the experimental reference system: authenticated HTTP and MCP lifecycle operations; bounded objective and experiment state; lease/claim/recovery; prompt-only worker execution; demo and OpenAI-compatible provider adapters; installable provider protocol; content-addressed local/S3-compatible artifacts; result submission; distinct evaluator identity check with per-agent bearer-token configuration; event history and lineage.

Not implemented: public deployment, multi-host database/queue, sandboxed arbitrary code execution, autonomous hypothesis generation, sealed benchmark custody, trusted independent evaluator, verified metric calculation, cost/token accounting, role-scoped authorization, tenant isolation, or production operations.

The local demo provider is synthetic. No online experiment, general AI improvement, or scientific validation is implied.

## Research invariants

Preserve raw inputs/outputs, versions, configuration, provenance, artifact digests, failures, null results, and disagreement. Freeze confirmatory protocols and keep held-out evaluation data inaccessible to the worker. Do not let an intervention proposer be its sole evaluator. Hashes establish content integrity, not authorship or truth. Do not infer hidden cognition from generated explanations.

## Historical assets

The historical Atlas v0.8 intervention, Research Core 1.1.2 pilot, public task banks, scoring rules, preregistrations, and reports remain research artifacts. They are not proof that the present Atlas architecture works. Keep historical files immutable; new work should use versioned protocols and executable records.

## Task routing

- Execute a research objective: `DISCOVERY.json`, `AGENT_PLATFORM.md`, worker/provider/controller code, and tests.
- Audit or change the record format: `ATLAS_RESEARCH_RECORD_SCHEMA.json`, `records.py`, `ledger.py`, and tests.
- Reproduce the historical pilot: `EXPERIMENT_PROTOCOL.md`, `runner.py`, historical inputs, and runner tests.
- Analyze reasoning artifacts: `reasoning.py`, `REASONING_LAB.md`, and tests.
- Review research validity: `RESEARCH_MODEL.md`, `RESEARCH_PROTOCOL.md`, and the exact relevant study artifacts.

A component belongs in the active system only if it executes research, preserves evidence, enables interoperability, or enforces a necessary scientific/operational constraint. Documentation is secondary and should be concise.
