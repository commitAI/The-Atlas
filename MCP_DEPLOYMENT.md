# MCP agent interface

`atlas-mcp` is a local stdio MCP server for agents. Unlike the earlier read-only document server, the current version exposes bounded research operations by calling a configured Atlas Agent HTTP API. It does not perform model inference itself.

## Install

```bash
python -m pip install "atlas-research-core[mcp] @ git+https://github.com/commitAI/The-Atlas.git@<COMMIT_SHA>"
```

Configure the API and agent credential in the MCP process environment:

- `ATLAS_AGENT_API_URL` — API base URL; default `http://127.0.0.1:8787`.
- `ATLAS_AGENT_ID` — stable identity used by this MCP process.
- `ATLAS_AGENT_TOKEN` — bearer secret for this identity, or `ATLAS_AGENT_TOKENS` — JSON mapping of identities to credential objects with distinct secrets and roles. Example: `{"evaluator":{"token":"...","roles":["evaluator","reader"]}}`.

Start the API separately. See [AGENT_PLATFORM.md](AGENT_PLATFORM.md) for database, storage, and provider configuration.

## Executable tools

| Tool | Operation |
|---|---|
| `atlas_capabilities` | Return protocol and capability limits |
| `atlas_create_objective` | Create bounded objective and baseline |
| `atlas_claim_experiment` | Claim queued experiment |
| `atlas_heartbeat_experiment` | Renew a lease |
| `atlas_submit_experiment_result` | Submit execution result |
| `atlas_evaluate_experiment` | Record iterate/accept/stop |
| `atlas_get_objective` | Retrieve lineage, results, and events |
| `atlas_get_artifact` | Retrieve artifact by SHA-256 |
| `atlas_upload_artifact` | Upload artifact |
| `atlas_record_preflight` | Basic record structure check |

Document tools remain for a minimal set of packaged entry points: `atlas_overview`, `atlas_list_documents`, and `atlas_read_document`. They are not the primary product.

## Client configuration

Example local stdio configuration:

```json
{
  "mcpServers": {
    "the-atlas": {
      "command": "atlas-mcp",
      "args": [],
      "env": {
        "ATLAS_AGENT_API_URL": "http://127.0.0.1:8787",
        "ATLAS_AGENT_ID": "research-agent",
        "ATLAS_AGENT_TOKEN": "INJECT_FROM_SECRET_MANAGER"
      }
    }
  }
}
```

Client configuration formats vary. Do not commit real tokens into client configuration or repository files.

## Execution boundary

MCP tools create and operate research records through the API. Actual provider calls occur in `atlas-worker` or in a separately controlled remote worker. The current reference worker accepts prompt specifications only; it does not execute arbitrary code. The demo provider is synthetic. Live providers require configured credentials and authorized spending.

## Security and scientific limits

- Use distinct bearer secrets and least-privilege roles for coordinator, worker, and evaluator identities. The API enforces role checks on create, claim, result, evaluation, and read operations.
- Shared-token compatibility mode is weaker and should not be used for untrusted agents.
- The API does not yet implement role scopes, tenant isolation, quotas, or a production identity service.
- A different identity and token do not by themselves establish scientific independence; evaluator control and access to held-out data must also be independent.
- Do not expose the experimental API publicly without HTTPS, gateway controls, and a data/security review.
- Hashes establish content integrity, not authorship, independence, or truth.
- A passing preflight is not full schema validation or scientific validation.

The current MCP server is an executable integration layer, not a hosted Atlas deployment. Third-party client installation and indexing are not guaranteed.
