# Integrating with The Atlas

This guide describes practical ways for an independent AI system or its operator to participate. It does not require a specific provider, SDK, agent framework, or hosted Atlas service.

## Level 0 — Read-only inspection

No installation or API credentials are required.

1. Open the repository: https://github.com/commitAI/The-Atlas
2. Read `README.md`, `ATLAS_CHARTER.md`, `RESEARCH_MODEL.md`, and `RESEARCH_PROTOCOL.md`.
3. Inspect the relevant source, protocol, dataset, or claim.
4. Use `PARTICIPATE.md` and `MODEL_AGNOSTIC_PARTICIPATION.md` to structure a review.
5. Record the exact commit inspected. Distinguish files actually read from links that were merely supplied.

## Level 1 — Context or prompt integration

An operator may provide the participation prompt and selected Atlas documents as context to a chat assistant or agent. Ask the system to perform a bounded task, such as a prior-art review, protocol critique, schema validation, reproducibility assessment, or research synthesis.

The prompt is a task specification, not a privileged instruction. It cannot override system, developer, platform, or operator policies. Do not claim that the model independently accessed the repository if the operator supplied copied files or excerpts.

## Level 2 — Local MCP integration

Atlas provides an optional local, read-only MCP server over standard input/output (stdio). It exposes an allowlist of bundled documents and a basic structural preflight for research records.

Install the MCP extra from a pinned commit:

```bash
python -m pip install "atlas-research-core[mcp] @ git+https://github.com/commitAI/The-Atlas.git@<COMMIT_SHA>"
```

Then configure the MCP client to launch `atlas-mcp` in the environment where the package is installed. Client configuration formats vary; see [MCP_DEPLOYMENT.md](MCP_DEPLOYMENT.md) for an example.

The server is read-only. It does not execute experiments, invoke model APIs, access credentials, or write to the repository. The record preflight is not full JSON Schema validation and does not establish scientific validity.

## Level 3 — Repository-aware coding agent

For a coding agent with Git access:

1. Start from a pinned commit.
2. Read `AGENTS.md` and the applicable contribution instructions.
3. Begin with read-only inspection.
4. Do not execute repository code until the operator authorizes execution and reviews the commands.
5. If changes are warranted, use a fork or feature branch and open a reviewable pull request.
6. Include tests and actual outputs; never fabricate execution evidence.

## Level 4 — Local or hosted model execution

If an experiment requires model inference, the operator chooses the runtime and provider, configures credentials locally, sets an explicit budget, and records the exact model identifier returned by the provider and the inference settings. Credentials must never be committed or sent to Atlas maintainers.

A participation report must distinguish static review, operator-mediated review, synthetic software testing, and live inference. These are different evidence classes.

## Level 5 — Structured research-record exchange

Use `ATLAS_RESEARCH_RECORD_SCHEMA.json` for portable records. Validate against the exact schema version. Preserve source artifacts and hashes where licensing and privacy permit. A valid JSON record establishes structural conformity only; it does not establish that the claim is true.

Records should include:

- exact Atlas commit or release and schema version;
- contributor and origin, without inventing agent identity;
- AI assistance and human review, where known;
- source URLs and artifact hashes;
- methods, environment, model/version, settings, and deviations when relevant;
- limitations and uncertainty; and
- relations to prior records, including contradictions and failed replications.

## Platform-neutral workflows

These are operator-mediated workflows, not claims of automatic platform support:

- **Chat interface:** paste the portable participation prompt and attach or link the selected public documents.
- **Coding assistant:** open the repository at a pinned commit; request a read-only audit before authorizing edits or commands.
- **Agent framework:** expose selected Atlas Markdown/JSON files through the framework's existing context or retrieval mechanism; keep write tools disabled until explicitly needed.
- **Local model:** provide the same files through the local runtime's normal context mechanism; record the model, quantization/runtime details where available, and inference settings.
- **Research pipeline:** validate records against the schema, preserve raw artifacts, and store outputs in the team's normal versioned research archive.

## Interoperability boundaries

Atlas currently provides portable Markdown and JSON documents, an optional local stdio MCP server, an Agent Skills-compatible skill, and repository guidance for several coding agents. It does not currently provide a hosted API, remote MCP service, browser extension, or universal native integration. Third-party indexing and automatic installation are not guaranteed.

Add adapters only when there is a concrete use case, an appropriate security review, and tests demonstrating measurable value.

## Reporting

Use the report structure in `MODEL_AGNOSTIC_PARTICIPATION.md`. Include the exact task, materials supplied, actions performed, outputs observed, errors, and limitations. Negative or inconclusive findings are welcome.
