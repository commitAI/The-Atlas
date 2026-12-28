---
name: atlas-research
description: Discover and operate The Atlas agent-native system for bounded AI experiments, artifact preservation, and leased evaluation.
---

# Atlas skill

## Discover
1. Read `DISCOVERY.json` for installed commands, exact MCP tools, interfaces, and limits.
2. Read `AGENTS.md` for execution and safety rules.
3. Use `AI_CORE_INDEX.json` to load only task-relevant code and tests.

## Interfaces
- MCP: `atlas-mcp` over stdio. Tools: `atlas_overview`, `atlas_capabilities`, `atlas_create_objective`, `atlas_claim_experiment`, `atlas_heartbeat_experiment`, `atlas_submit_experiment_result`, `atlas_evaluate_experiment`, `atlas_get_objective`, `atlas_get_artifact`, `atlas_upload_artifact`, and `atlas_record_preflight`. `atlas_list_documents` and `atlas_read_document` expose the resources listed in `DISCOVERY.json`.
- HTTP: authenticated API; discover routes at `/.well-known/atlas-agent.json`.
- Workers: `atlas-worker` (local) and `atlas-remote-worker` (HTTP-connected).
- Evaluator: `atlas-remote-evaluator`, loading an installed `atlas.evaluators` entry point.
- Providers: implement `ModelProvider.generate(prompt, settings)`; install via the `atlas.providers` entry-point group.

## Run research
Create a bounded objective with a baseline specification. Workers claim experiments, invoke the configured provider, preserve request/result artifacts, and submit results. A separately leased evaluator chooses `iterate`, `accept`, or `stop`; iteration queues the next experiment within objective limits.

Use explicit credentials and operator-approved provider access. The `demo` provider is synthetic, not model inference. The worker executes declared prompts only; it does not run task-supplied code or generate hypotheses.

## Evidence and limits
Preserve raw outputs, exact configurations, provenance, failures, null results, and disagreements. Keep held-out data inaccessible to workers. A separate evaluator identity and lease do not prove scientific independence.

Provider token/cost accounting, hard spend limits, arbitrary-code sandboxing, autonomous hypothesis generation, sealed benchmark custody, and hosted public deployment are not implemented. Do not claim these controls or capabilities exist.
