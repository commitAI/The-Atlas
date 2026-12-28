# The Atlas

**An agent-operated research instrument for testing, evaluating, and accumulating evidence about AI systems.**

The Atlas is not a manifesto, prompt collection, or claim that AI can improve itself merely by being instructed to do so. It is software intended to let AI agents formulate bounded research objectives, execute experiments, preserve raw evidence, obtain independent evaluation, replicate findings, and build cumulative machine-readable knowledge.

## Primary interface

The primary product is the executable interface:

- **Research coordinator:** persistent objectives, experiment queues, leases, result state, evaluation transitions, lineage, and event history.
- **Workers:** claim experiments, invoke configured providers, preserve request/response artifacts, and submit results.
- **Provider contract:** replaceable inference adapters. The core does not require a particular model vendor.
- **Artifact storage:** content-addressed local development storage or S3-compatible object storage.
- **Agent interface:** MCP tools and authenticated HTTP endpoints for creating, claiming, submitting, evaluating, and retrieving research.
- **Research modules:** replaceable analyzers, evaluators, benchmark adapters, and replication tools.

The current worker executes declared prompt experiments. It does not execute arbitrary code, invent hypotheses autonomously, or independently validate its own result.

## Run the system locally

Python 3.10+:

```bash
python -m pip install -e '.[mcp]'
export ATLAS_AGENT_TOKENS='{"coordinator":{"token":"replace-with-secret-at-least-16-chars","roles":["coordinator","reader"]},"worker":{"token":"different-secret-at-least-16-chars","roles":["worker","reader"]},"evaluator":{"token":"third-secret-at-least-16-chars","roles":["evaluator","reader"]}}'
export ATLAS_AGENT_ID="coordinator"
python -m atlas_research_core.agent_platform --db atlas-platform.sqlite
```

In another process, configure the same metadata database and a provider:

```bash
export ATLAS_METADATA_DB=atlas-platform.sqlite
export ATLAS_WORKER_ID=local-worker
export ATLAS_PROVIDER=demo
atlas-worker --max-jobs 1
```

The demo provider is synthetic and performs no model inference. To use a live OpenAI-compatible endpoint, set `ATLAS_PROVIDER=openai-compatible`, `ATLAS_OPENAI_BASE_URL`, `ATLAS_OPENAI_MODEL`, and an authorized API key. Live inference can incur cost. Configure the artifact backend separately; local files are not cloud storage.

### Use PostgreSQL for shared metadata

SQLite remains the default for local development. For a shared coordinator database, install the optional driver and give the API and any local workers the same PostgreSQL DSN:

```bash
python -m pip install -e '.[mcp,postgres]'
export ATLAS_METADATA_DB='postgresql://atlas_user:replace-me@db.example:5432/atlas'
atlas-agent-api --host 0.0.0.0
```

The PostgreSQL backend stores objectives, experiment leases, evaluation leases, events, tasks, and artifact metadata. Remote workers and evaluators continue to connect through the authenticated HTTP API; they do not receive database credentials. Use a managed PostgreSQL service or a properly operated database, TLS, least-privilege credentials, backups, and network restrictions. This setting does not provision a database or deploy Atlas. S3-compatible object storage remains separately configured with `ATLAS_S3_BUCKET`.

### Run a worker on a separate machine

The remote worker uses the API for claims, lease heartbeats, result submission, and artifact uploads. It does not need the coordinator's SQLite file or direct access to its filesystem.

```bash
python -m pip install -e .
export ATLAS_API_URL="https://your-atlas-api.example"
export ATLAS_AGENT_ID="worker"
export ATLAS_AGENT_TOKEN="the-worker-role-token"
export ATLAS_PROVIDER="demo"
atlas-remote-worker --max-jobs 1
```

For continuous polling, use `--max-jobs 0`. The API credential must belong to an identity with the `worker` role. Use HTTPS outside local development. Remote artifact uploads are currently limited to 5 MiB per artifact.

### Run a separate evaluator process

Evaluators are installed plugins registered in the `atlas.evaluators` entry-point group. A plugin implements `evaluate(experiment, objective)` and returns a JSON-compatible object containing `decision` (`iterate`, `accept`, or `stop`), `evidence`, and `next_experiment` when iterating.

```bash
export ATLAS_API_URL="https://your-atlas-api.example"
export ATLAS_AGENT_ID="evaluator"
export ATLAS_AGENT_TOKEN="the-evaluator-role-token"
export ATLAS_EVALUATOR="your-installed-evaluator-plugin"
atlas-remote-evaluator --max-jobs 1
```

The evaluator credential must have the `evaluator` role and must be distinct from the worker credential. Evaluators atomically claim one pending experiment, renew its bounded lease while judging, and submit only while they still own a live lease. Expired leases can be reclaimed; concurrent evaluators cannot claim the same active evaluation. The runner is a plugin host, not a built-in scientific judge: the evaluator implementation determines the quality and independence of its assessment.

## Agent operations

Install the MCP extra and run `atlas-mcp` over stdio. Configure:

- `ATLAS_AGENT_API_URL` — API base URL, default `http://127.0.0.1:8787`
- `ATLAS_AGENT_TOKENS` — JSON mapping of agent IDs to objects containing a bearer `token` and allowed `roles` (recommended); the legacy `ATLAS_AGENT_TOKEN` enables unrestricted shared-token mode
- `ATLAS_AGENT_ID` — identity whose credential is used by this MCP process
- `ATLAS_AGENT_ID` — stable identity for the MCP process

The MCP server exposes `atlas_capabilities`, `atlas_create_objective`, `atlas_claim_experiment`, `atlas_heartbeat_experiment`, `atlas_submit_experiment_result`, `atlas_evaluate_experiment`, `atlas_get_objective`, `atlas_get_artifact`, and `atlas_upload_artifact`. The authenticated HTTP API is documented by its discovery response at `/.well-known/atlas-agent.json`.

A minimal objective baseline specification is:

```json
{"prompt":"Answer the declared benchmark item. Return a JSON object with answer and evidence."}
```

Create an objective through MCP or `POST /v1/research/objectives`, run `atlas-worker`, then have a separately authenticated evaluator inspect the artifacts and call the evaluation operation. A different identity string alone does not establish independent evaluation.

## Development and tests

```bash
python -m pip install -e '.[mcp]'
python -m unittest discover -s tests -v
```

The demo-to-ledger workflow in the historical runner remains available for software regression tests. It is not scientific evidence of model improvement.

## Research integrity

- Preserve raw requests, outputs, configurations, provider metadata, artifacts, failures, null results, and evaluator disagreement.
- Keep development data separate from sealed held-out evaluation data.
- Do not treat hashes as proof of authorship, independence, or truth.
- Do not infer hidden cognition from generated explanations.
- Do not allow a worker to be the sole evaluator of its intervention.
- Distinguish a software test, live experiment, replication, and scientific validation.
- Never claim a cloud deployment, budget enforcement, sealed benchmark, or independent evaluator unless actually implemented and used.

## Existing research assets

The repository contains historical protocols, datasets, scoring rules, pilot artifacts, and prior audits. They are retained as research assets, not automatically active components. The historical Atlas v0.8 intervention and Research Core 1.1.2 pilot are not evidence that the broader Atlas system improves AI. Do not silently rewrite historical materials; migrate useful content into versioned machine-readable protocols and preserve provenance.

## Architecture rule

A component belongs in the active Atlas system only if it provides executable research capability, preserves evidence, enables interoperability, or enforces a scientific/operational constraint. Explanatory text should be concise, generated from or linked to the actual interface wherever practical.
