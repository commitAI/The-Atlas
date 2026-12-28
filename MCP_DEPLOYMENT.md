# MCP interface

`atlas-mcp` is a local stdio MCP server. It forwards research operations to a separately running authenticated Atlas HTTP API; it does not perform model inference.

## Install

```bash
python -m pip install -e '.[mcp]'
```

Configure the MCP process with:

- `ATLAS_AGENT_API_URL` — API base URL (default `http://127.0.0.1:8787`).
- `ATLAS_AGENT_ID` — stable identity.
- `ATLAS_AGENT_TOKEN` or `ATLAS_AGENT_TOKENS` — credential; prefer distinct tokens and explicit roles.

Start the API separately. See [README.md](README.md) for complete local, PostgreSQL, and remote-worker setup and [AGENT_PLATFORM.md](AGENT_PLATFORM.md) for HTTP routes.

## Tools

- `atlas_capabilities`
- `atlas_create_objective`
- `atlas_claim_experiment`
- `atlas_heartbeat_experiment`
- `atlas_submit_experiment_result`
- `atlas_evaluate_experiment`
- `atlas_get_objective`
- `atlas_get_artifact`
- `atlas_upload_artifact`
- `atlas_record_preflight` (basic structure check only)

The MCP server also packages limited document-discovery tools. Research operations are the primary interface.

## Security and execution

Never commit credentials. Use HTTPS outside local development and distinct least-privilege identities for coordinator, worker, and evaluator processes. Shared-token compatibility mode is weaker.

Actual provider calls occur in workers. The reference worker accepts prompt experiments only and does not execute arbitrary code. The demo provider is synthetic; live providers require authorized credentials and spending approval. Evaluator leases prevent simultaneous claims but do not establish scientific independence. The API is not a hosted deployment or production security boundary.
