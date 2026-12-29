# HTTP agent platform

The HTTP API is the shared control plane for coordinators, workers, and evaluators. Its machine contract is published at `/.well-known/atlas-agent.json`.

## Implementation map

- `agent_platform.py`: authenticated HTTP API and discovery.
- `research_controller.py`: objectives, experiment/evaluator leases, transitions, lineage, and events.
- `worker.py`, `remote_worker.py`: local and HTTP-connected prompt workers.
- `remote_evaluator.py`: leased evaluator plugin host.
- `providers.py`: replaceable model-provider contract and adapters.
- `artifact_store.py`: content-addressed local/S3-compatible artifacts.
- `database.py`: SQLite/PostgreSQL connection adapter.
- `mcp_server.py`: MCP client interface to the HTTP API.

## Configuration

See [README.md](README.md) for runnable local, PostgreSQL, and remote-process examples. SQLite is the local default. PostgreSQL is optional shared metadata storage; install `.[postgres]` and set `ATLAS_METADATA_DB` to a PostgreSQL DSN. This does not provision infrastructure.

Use `ATLAS_AGENT_TOKENS` with distinct identities, secrets, and least-privilege roles. Legacy shared-token modes are unrestricted compatibility paths. The current API is experimental and does not provide tenant isolation, quotas, or a production identity boundary.

## Legacy generic task queue

The older `/v1/tasks` queue remains for compatibility. Its claims have no renewable lease, heartbeat, or expiry/recovery. Do not use it for unattended distributed research. Use research objectives and the leased experiment/evaluator lifecycle above.

The local `atlas-workbench` and `atlas-reasoning-lab` commands are separate prototypes, not the shared control plane. They bind to localhost by default and are not authenticated network services; do not expose them to an untrusted network.

## HTTP operations

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness |
| GET | `/.well-known/atlas-agent.json` | Machine discovery |
| POST | `/v1/research/objectives` | Create objective and baseline |
| POST | `/v1/research/claim` | Claim queued experiment |
| POST | `/v1/research/experiments/{id}/heartbeat` | Renew experiment lease |
| POST | `/v1/research/experiments/{id}/results` | Submit worker result |
| GET | `/v1/research/evaluations/pending` | List pending evaluations |
| POST | `/v1/research/evaluations/claim` | Claim pending evaluation |
| POST | `/v1/research/experiments/{id}/evaluation-heartbeat` | Renew evaluator lease |
| POST | `/v1/research/experiments/{id}/evaluation` | Submit evaluator decision |
| GET | `/v1/research/objectives/{id}` | Retrieve lineage and events |
| POST | `/v1/artifacts` | Upload artifact |
| GET | `/v1/artifacts/{sha256}` | Retrieve artifact |

Research and artifact routes require bearer authentication and an agent identity. Consult the live discovery response and implementation for exact request/response schemas.

## Boundaries

Workers execute prompt specifications only; they do not run arbitrary task code. The evaluator command hosts a plugin and enforces exclusive renewable leases, but does not guarantee evaluator quality or scientific independence. Live provider calls may incur costs. Configured experiment spend budgets use transactional reservations and conservative settlement from authoritative evidence where a provider supports reconciliation. Unsupported or ambiguous provider outcomes remain unknown. Atlas reservations are not provider-side hard spending caps. There is no hosted public deployment or production security boundary.
