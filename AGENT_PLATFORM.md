# Agent execution platform

The active Atlas path is executable: authenticated agent operations create bounded objectives, workers claim and execute prompt experiments, artifacts are stored by content digest, and a distinct evaluator records an iterate/accept/stop decision.

## Components

- `agent_platform.py`: authenticated HTTP API and machine discovery at `/.well-known/atlas-agent.json`.
- `research_controller.py`: objective/experiment state machine, leases, lineage, events, and bounded iteration.
- `worker.py`: `atlas-worker` CLI; claims a job, invokes one configured provider, stores request/response artifacts, and submits the result.
- `providers.py`: `ModelProvider.generate(prompt, settings)` contract, built-in synthetic demo and OpenAI-compatible adapters, plus `atlas.providers` entry-point plugins.
- `artifact_store.py`: local development and S3-compatible content-addressed storage.
- `mcp_server.py`: MCP operations that call the authenticated HTTP API.

The worker accepts a declared `prompt` field only. It does not execute arbitrary task code, generate hypotheses, run tools inside a sandbox, or evaluate its own result.

## Local execution

Start the API with a persistent metadata database:

```bash
python -m pip install -e '.[mcp]'
export ATLAS_AGENT_TOKENS='{"coordinator":"replace-with-secret-at-least-16-chars","evaluator":"different-secret-at-least-16-chars"}'
python -m atlas_research_core.agent_platform --host 127.0.0.1 --port 8787 --db atlas-platform.sqlite
```

Configure the MCP process with the coordinator identity and its credential, then run `atlas-mcp` through an MCP client:

```bash
export ATLAS_AGENT_ID=coordinator
export ATLAS_AGENT_TOKENS='{"coordinator":"replace-with-secret-at-least-16-chars","evaluator":"different-secret-at-least-16-chars"}'
export ATLAS_AGENT_API_URL=http://127.0.0.1:8787
atlas-mcp
```

Create an objective through `atlas_create_objective`. Its baseline specification must contain a prompt, for example:

```json
{"prompt":"Answer the declared task. Return a JSON object containing the answer and concise evidence."}
```

Run a local worker against the same database:

```bash
export ATLAS_METADATA_DB=atlas-platform.sqlite
export ATLAS_WORKER_ID=worker-01
export ATLAS_PROVIDER=demo
atlas-worker --max-jobs 1
```

The demo provider is synthetic and does not call a model. For live inference, configure `ATLAS_PROVIDER=openai-compatible`, `ATLAS_OPENAI_BASE_URL`, `ATLAS_OPENAI_MODEL`, and an authorized API key. The provider uses the configured endpoint and may incur cost. Do not run it without explicit access and budget authorization.

The API and worker share the same SQLite metadata file. This is a single-host development arrangement, not a horizontally scalable hosted deployment. Local artifact storage is not cloud storage.

## Shared cloud artifacts

To use an S3-compatible object store, install `.[cloud]` and set `ATLAS_S3_BUCKET`, optionally `ATLAS_S3_ENDPOINT_URL`, `ATLAS_S3_PREFIX`, and `AWS_DEFAULT_REGION`. Supply credentials using a secret manager or workload identity. Objects are addressed by SHA-256 and verified on retrieval. Keep buckets private and configure retention/versioning appropriate to the data.

## Authentication

Preferred mode: `ATLAS_AGENT_TOKENS` is a JSON object mapping each `X-Atlas-Agent` identity to a distinct bearer secret of at least 16 characters. A token is accepted only for its mapped identity. This allows separate coordinator/evaluator credentials and prevents accidental identity substitution with the wrong credential.

Legacy `ATLAS_AGENT_TOKEN` shared-token mode remains for compatibility and local tests. It does not provide strong agent identity separation. Neither mode currently provides role-based scopes, tenant isolation, quotas, or a full public-service security boundary. Put any internet-facing deployment behind HTTPS and a reviewed identity-aware gateway.

## HTTP operations

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness |
| GET | `/.well-known/atlas-agent.json` | Machine capability discovery |
| POST | `/v1/research/objectives` | Create objective and baseline |
| POST | `/v1/research/claim` | Claim queued experiment |
| POST | `/v1/research/experiments/{id}/heartbeat` | Renew active lease |
| POST | `/v1/research/experiments/{id}/results` | Submit worker result |
| POST | `/v1/research/experiments/{id}/evaluation` | Independent iterate/accept/stop decision |
| GET | `/v1/research/objectives/{id}` | Retrieve lineage, events, results |
| POST | `/v1/artifacts` | Upload content-addressed artifact |
| GET | `/v1/artifacts/{sha256}` | Retrieve artifact |

All `/v1/*` routes require bearer authentication and a stable agent identity header.

## MCP tools

`atlas_capabilities`, `atlas_create_objective`, `atlas_claim_experiment`, `atlas_heartbeat_experiment`, `atlas_submit_experiment_result`, `atlas_evaluate_experiment`, `atlas_get_objective`, `atlas_get_artifact`, and `atlas_upload_artifact` call the API. `atlas_record_preflight` performs only basic record-shape checks. The MCP process itself does not invoke models or execute arbitrary code.

## Actual limits

Implemented: local API, persistent SQLite coordinator, bounded experiment queue, lease recovery, prompt-only provider worker, provider protocol, synthetic and OpenAI-compatible adapters, provider plugins, local/S3-compatible artifact storage, API/MCP lifecycle operations, per-agent bearer-token mapping, and tests for the worker and API lifecycle.

Not implemented: public internet deployment, managed database/queue, horizontal scaling, sandboxed arbitrary-code execution, autonomous hypothesis generation, trusted evaluator service, sealed benchmark custody, independently verified metrics, token/cost accounting, role-scoped permissions, tenant isolation, or production operations/retention controls.

No internet-hosted experiment or model improvement is claimed by this implementation. Use the exact test results from CI to establish software behavior; software tests are not scientific validation.
