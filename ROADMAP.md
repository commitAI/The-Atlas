# Atlas engineering and research priorities

**Status:** Engineering priorities, not claims of completion. Source code, schemas, CI results, and actual experiment artifacts determine status.

## Operating principle

Build an agent-operated research instrument, not a document collection. Every active component must execute research, preserve evidence, enable interoperability, or enforce a necessary scientific/operational constraint. Prefer established tools over duplicate infrastructure.

## Current executable baseline

- HTTP API and MCP lifecycle operations.
- SQLite objective/experiment coordinator with leases, lineage, event history, and bounded iteration.
- Prompt-only worker with synthetic and OpenAI-compatible providers.
- Provider protocol with plugin entry points.
- Local and S3-compatible content-addressed artifact storage.
- Machine-readable capability discovery and tests.

This is an experimental single-host reference system. It is not a public cloud service or self-sufficient autonomous scientist.

## Priority 1 — Verify and harden the working loop

- Run full CI on supported Python versions.
- Test objective creation → worker claim → provider call → artifact persistence → result submission → independent evaluation → follow-up experiment.
- Verify failure, lease expiry, duplicate submission, concurrent claims, and terminal-state behavior.
- Ensure API and worker share one metadata store and artifact references are retrievable.
- Add schema validation and strict bounds to all network inputs.

Exit condition: repeatable integration tests pass and the limits are accurately exposed by discovery.

## Priority 2 — Real identity, execution, and budget boundaries

- Replace prototype identity checks with scoped credentials and roles.
- Isolate workers and evaluators.
- Add enforceable run/time/token/cost budgets and record provider usage.
- Add sandboxed executors only for explicitly supported task types; never execute arbitrary task payloads in the API process.
- Make evaluator access to sealed data independent of worker access.

Exit condition: an agent cannot escalate privileges by changing a header, exceed a declared budget, or inspect held-out answers through the worker interface.

## Priority 3 — Durable multi-agent infrastructure

- Introduce a supported shared database and queue for multi-host workers.
- Deploy object storage with lifecycle, retention, encryption, and access policies.
- Add observability, retries, cancellation, health checks, and operational recovery.
- Deploy behind HTTPS and identity-aware access controls only after security review.

Exit condition: workers can operate across hosts without SQLite file sharing or lost experiment state.

## Priority 4 — Research modules and independent evaluation

- Define versioned task, experiment, result, evaluator, and artifact contracts.
- Integrate mature evaluation frameworks rather than rebuilding them.
- Add independently validated metric evaluators and evaluator disagreement records.
- Add replication workflows and claim-to-evidence retrieval.

Exit condition: the system can produce reproducible evidence and independent evaluators can challenge or reject worker claims.

## Priority 5 — Autonomous research loops

- Add agent-driven hypothesis and intervention proposal as optional modules.
- Require explicit falsification criteria, baselines, controls, and held-out evaluation before execution.
- Permit bounded iterative design with independent evaluation at each step.
- Preserve negative results and stop when the evidence does not justify another experiment.

Exit condition: an agent can autonomously execute a bounded research cycle and produce evidence that survives independent replication. Do not call this recursive self-improvement without direct evidence.

## Historical research

Retain the Atlas v0.8 intervention, Research Core 1.1.2 pilot, task banks, preregistrations, audits, and reports for audit/reproduction. They are not active execution infrastructure. Do not silently edit historical data or treat pilot outcomes as validation of the current system.
