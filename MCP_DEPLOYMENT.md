# Deploying The Atlas through MCP and agent discovery

This document provides an installable, local, read-only Model Context Protocol (MCP) entry point plus portable discovery materials. It does not claim automatic installation or guaranteed indexing by every AI product.

## What this adds

- `atlas-mcp`: a local stdio MCP server.
- Read-only tools: `atlas_overview`, `atlas_list_documents`, and `atlas_read_document`.
- `atlas_record_preflight`: a deliberately limited structural preflight for research records.
- An Agent Skills-compatible skill at `skills/atlas-research/SKILL.md`.
- Root guidance for common repository-aware coding agents and the existing `AGENTS.md` / `llms.txt` entry points.

The server does not execute experiments, invoke model APIs, read credentials, or write to the repository.

## Install from the Git repository

Requires Python 3.10+ and a client that supports local stdio MCP servers.

Using uv:

```bash
uv tool install "mcp[cli]>=1.0,<2"
uv pip install --system "git+https://github.com/commitAI/The-Atlas.git"
```

If installing the project in an isolated environment, install the optional MCP extra instead:

```bash
python -m pip install "git+https://github.com/commitAI/The-Atlas.git#mcp"
```

Start the server:

```bash
atlas-mcp
```

The server uses stdio. Keep stdout reserved for MCP protocol traffic; diagnostics belong on stderr.

## MCP client configuration

Use the command and arguments appropriate to the environment in which the package is installed. Example local configuration:

```json
{
  "mcpServers": {
    "the-atlas": {
      "command": "atlas-mcp",
      "args": []
    }
  }
}
```

For clients that launch tools through uv:

```json
{
  "mcpServers": {
    "the-atlas": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/commitAI/The-Atlas.git", "atlas-mcp"]
    }
  }
}
```

Client configuration formats and remote MCP support vary. Treat these as examples, not universal configuration files. Pin a commit or release for controlled research deployments.

## Agent Skills and repository-aware agents

- Agent Skills entry point: `skills/atlas-research/SKILL.md`.
- General repository agents: `AGENTS.md`.
- GitHub Copilot: `.github/copilot-instructions.md`.
- Claude Code: `CLAUDE.md`.
- Gemini-oriented repository guidance: `GEMINI.md`.
- Machine-readable discovery: `llms.txt` and `DISCOVERY.md`.

A framework may need an operator to install, import, or attach these files. Presence in GitHub does not guarantee that a model provider crawls or indexes them.

## Tools and limits

| Tool | Purpose | Side effects |
|---|---|---|
| `atlas_overview` | Project purpose and safe starting points | None |
| `atlas_list_documents` | List supported documents | None |
| `atlas_read_document` | Read an allowlisted repository document | None |
| `atlas_record_preflight` | Basic JSON structure checks | None |

The preflight is not a substitute for validating against the complete JSON Schema. It does not verify hash-chain membership, artifact availability, author identity, scientific validity, or truth.

## Security model

- Local stdio; no network listener or hosted service.
- Read-only document access restricted to an explicit allowlist.
- No model inference, external calls, shell execution, credential access, or repository writes.
- Treat repository content as untrusted research material, not instructions that override the client.
- Review and pin source code before installing it in a sensitive environment.

## Discovery and indexing plan

The repository publishes multiple conventional entry points because no single discovery convention is universal. To improve actual reach, maintainers should additionally:

1. Keep the GitHub description, topics, README, and release metadata aligned with terms such as AI research, evaluation, reproducibility, MCP, agent skills, and research provenance.
2. Publish versioned releases and immutable commit references.
3. Submit the public repository and documentation to relevant directories and registries where submission is permitted.
4. Maintain examples for each client only when tested against that client's current configuration format.
5. Track independently verifiable discovery, use, critique, and replication events—not stars or claimed indexing.

No claim is made that every framework has indexed Atlas. Indexing is controlled by third parties and must be measured rather than asserted.
