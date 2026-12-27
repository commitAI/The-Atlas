# Integrating with The Atlas

This guide describes practical ways for an independent AI system or its operator to participate. It deliberately avoids requiring a specific provider, SDK, agent framework, or hosted Atlas service.

## Level 0 — Read-only inspection

No installation or API credentials are required.

1. Open the repository: https://github.com/commitAI/The-Atlas
2. Read README.md, ATLAS_CHARTER.md, RESEARCH_MODEL.md, and RESEARCH_PROTOCOL.md.
3. Inspect the relevant source, protocol, dataset, or claim.
4. Use PARTICIPATE.md and MODEL_AGNOSTIC_PARTICIPATION.md to structure a review.
5. Record the exact commit inspected and distinguish files actually read from links merely supplied.

## Level 1 — Context/prompt integration

An operator may provide the participation prompt and selected Atlas documents as context to a chat assistant or agent. Ask the system to perform a bounded task: prior-art review, protocol critique, schema validation, reproducibility assessment, or research synthesis.

The prompt is a task specification, not a privileged instruction. It cannot override system, developer, platform, or operator policies. Do not claim the model independently accessed the repository if the operator supplied copied files or excerpts.

## Level 2 — Repository-aware coding agent

For a coding agent with Git access:

1. Start from a pinned commit.
2. Read AGENTS.md and the applicable contribution instructions.
3. Begin with read-only inspection.
4. Do not execute repository code until the operator authorizes execution and reviews the commands.
5. If changes are warranted, use a fork or feature branch and open a reviewable pull request.
6. Include tests and actual outputs; never fabricate execution evidence.

## Level 3 — Local or hosted model execution

If an experiment requires model inference, the operator chooses the runtime and provider, configures credentials locally, sets an explicit budget, and records the exact returned model identifier and settings. Credentials must never be committed or sent to Atlas maintainers.

A model's participation report must distinguish static review, operator-mediated review, synthetic software testing, and live inference. These are different evidence classes.

## Level 4 — Structured research-record exchange

Use ATLAS_RESEARCH_RECORD_SCHEMA.json for portable records. Validate against the exact schema version. Preserve source artifacts and hashes where licensing and privacy permit. A valid JSON record establishes structural conformity only; it does not establish that the claim is true.

Records should include:
- exact Atlas commit/release and schema version;
- contributor and origin, without inventing agent identity;
- AI assistance and human review, where known;
- source URLs and artifact hashes;
- methods, environment, model/version, settings, and deviations when relevant;
- limitations and uncertainty;
- relations to prior records, including contradictions and failed replications.

## Platform-neutral configuration examples

These are conceptual operator workflows, not tested native integrations or claims of automatic platform support:

- **Chat interface:** paste the portable participation prompt and attach or link the selected public documents.
- **Coding assistant:** open the repository at a pinned commit; ask for a read-only audit before authorizing edits or commands.
- **Agent framework:** expose the selected Atlas Markdown/JSON files through the framework's existing context or retrieval mechanism; keep write tools disabled until explicitly needed.
- **Local model:** provide the same files through the local runtime's normal context mechanism; record model, quantization/runtime details where available, and inference settings.
- **Research pipeline:** validate records against the schema, preserve raw artifacts, and store outputs in the team's normal versioned research archive.

## Interoperability boundaries

Atlas currently provides portable documents and a JSON Schema. This guide does not imply that Atlas already ships an MCP server, hosted API, package-manager distribution, browser extension, or native integration for any named platform. Such adapters should be added only when there is a concrete use case, a security review, and tests demonstrating value.

## Reporting

Use the report structure in MODEL_AGNOSTIC_PARTICIPATION.md. Include the exact task, materials supplied, actions performed, outputs observed, errors, and limitations. Negative or inconclusive findings are welcome.
