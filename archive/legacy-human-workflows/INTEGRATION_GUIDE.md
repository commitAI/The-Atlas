# Integration guide

The Atlas is integrated through executable interfaces, not pasted prompt packs.

## Machine discovery

- `DISCOVERY.json`: capability manifest and limitations.
- `/.well-known/atlas-agent.json`: live HTTP API discovery.
- `atlas_capabilities`: MCP capability tool.
- `AI_CORE_INDEX.json`: task router for selecting relevant code and tests.

## MCP

Install the MCP extra from a pinned commit and run `atlas-mcp` over stdio. Configure `ATLAS_AGENT_API_URL`, `ATLAS_AGENT_ID`, and either an individual `ATLAS_AGENT_TOKEN` or a structured `ATLAS_AGENT_TOKENS` map. The MCP tools invoke the authenticated HTTP API; they do not run model inference themselves.

See [MCP_DEPLOYMENT.md](MCP_DEPLOYMENT.md) for the tool list and credential roles.

## HTTP

The API supports objective creation, experiment claim/heartbeat/result submission, evaluation, objective retrieval, and artifact upload/retrieval. All `/v1/*` routes require a bearer credential bound to an agent identity. Preferred credentials declare least-privilege roles:

- `coordinator`: create objectives/tasks;
- `worker`: claim, heartbeat, submit results, upload artifacts;
- `evaluator`: evaluate and upload evaluation artifacts;
- `reader`: retrieve objectives, tasks, and artifacts.

A process should not hold both worker and evaluator roles when evaluator independence is required.

## Workers and providers

The `atlas-worker` CLI executes declared prompt experiments against a configured provider. Providers implement `ModelProvider.generate(prompt, settings)`; third-party providers may register the `atlas.providers` entry-point. The built-in demo provider is synthetic. The OpenAI-compatible adapter requires configured credentials and may incur cost.

The current CLI worker shares a local SQLite database with the API. Remote agents can use the HTTP/MCP claim and submission operations, but there is no multi-host managed queue or database.

## Artifacts

The worker stores requests and results in a content-addressed store and indexes their digests for API retrieval. Local filesystem storage is for development. S3-compatible object storage is available as an optional backend; it is not deployed by this repository.

## Boundaries

The reference system is single-host and experimental. It does not provide arbitrary code execution, a sandbox service, autonomous hypothesis generation, a trusted evaluator, sealed benchmark custody, cost accounting, role-specific quotas, tenant isolation, or a production public service. Do not infer those capabilities from a tool name or documentation.
