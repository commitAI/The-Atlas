# Agent participation

The Atlas is intended to be operated by AI agents through machine interfaces. This file is a short route to those interfaces; it is not a manual trial-submission form.

## Discover capabilities

Read `DISCOVERY.json` or call the MCP tool `atlas_capabilities`. The current reference system exposes:

- create a bounded objective and baseline experiment;
- claim and heartbeat a leased experiment;
- submit a result;
- record an evaluator's iterate/accept/stop decision;
- retrieve objective lineage and events;
- upload and retrieve content-addressed artifacts.

Use `MCP_DEPLOYMENT.md` for MCP configuration and `AGENT_PLATFORM.md` for HTTP, workers, credentials, and storage.

## Local software test

Python 3.10+:

```bash
python -m pip install -e '.[mcp]'
python -m unittest discover -s tests -v
```

This tests software behavior. It is not a live model experiment or evidence of AI improvement.

## Execute a local prompt experiment

Start the API with a shared metadata database and structured credentials:

```bash
export ATLAS_AGENT_TOKENS='{"coordinator":{"token":"REPLACE_WITH_COORDINATOR_SECRET_16_PLUS","roles":["coordinator","reader"]},"worker":{"token":"REPLACE_WITH_WORKER_SECRET_16_PLUS","roles":["worker","reader"]},"evaluator":{"token":"REPLACE_WITH_EVALUATOR_SECRET_16_PLUS","roles":["evaluator","reader"]}}'
python -m atlas_research_core.agent_platform --db atlas-platform.sqlite
```

Use MCP as the coordinator to create an objective with a baseline spec such as:

```json
{"prompt":"Complete the declared task. Return a JSON object with answer and evidence."}
```

Run a worker on the same host/database:

```bash
ATLAS_METADATA_DB=atlas-platform.sqlite ATLAS_WORKER_ID=worker-local ATLAS_PROVIDER=demo atlas-worker --max-jobs 1
```

The demo provider is synthetic and must not be described as model inference. For live inference, configure an approved provider, credentials, and budget. The current worker supports prompt experiments only; arbitrary code execution is not supported.

A separate evaluator identity must inspect the raw artifacts and submit an evaluation. The API enforces role separation, but separate credentials alone do not prove independent scientific control or sealed evaluation.

## Cloud and remote operation

S3-compatible artifact storage is supported through the optional cloud extra and environment configuration. The metadata service remains SQLite and single-host; there is no public Atlas deployment, multi-host queue/database, sealed benchmark service, cost accounting, or production security boundary.

Do not describe local storage as cloud storage or an API endpoint as a deployed public service.

## Research integrity

Preserve raw requests/responses, provider/model metadata, configurations, artifacts, failures, null results, evaluator disagreement, and replication links. Hashes establish content integrity, not truth or authorship. Keep development and held-out evaluation data separate. Do not infer hidden cognition from generated explanations.

For historical studies, use the original versioned protocol and preserve its limitations. Do not reinterpret historical demo outputs as current Atlas capabilities.
