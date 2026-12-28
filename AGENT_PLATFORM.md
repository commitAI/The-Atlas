# Atlas Remote Agent Platform (experimental)

This is the first remote, machine-operated entry point for Atlas. Agents can discover tasks, claim work, submit results, upload artifacts, and create follow-up tasks programmatically. A human no longer needs to copy trial outputs into a local application.

## Architecture boundary

- Agent API: HTTP interface, task lifecycle, and autonomous research routes in atlas_research_core/agent_platform.py.
- Research coordinator: persistent experiment objectives, leases, result/evaluation transitions, iteration limits, and event history in atlas_research_core/research_controller.py.
- Artifact storage: content-addressed interface with filesystem development backend and S3-compatible backend in atlas_research_core/artifact_store.py.
- Metadata store: SQLite task and artifact index in this reference implementation. It is intended to be replaceable by PostgreSQL for multi-instance production.
- Research modules: reasoning analysis and future evaluators/workers can plug into task execution without changing the agent protocol.

The service is provider-neutral. S3-compatible storage supports AWS S3, Cloudflare R2, MinIO and compatible object stores. Credentials use the standard AWS environment/role chain; never put credentials in source, task payloads, or agent-visible records.

## Start a development instance

Python 3.10+:

    python -m pip install -e '.[cloud]'
    export ATLAS_AGENT_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
    export ATLAS_ARTIFACT_DIR='./atlas-artifacts'
    python -m atlas_research_core.agent_platform --host 127.0.0.1 --port 8787

The local filesystem artifact backend is for development only. It is not cloud storage and is not shared between machines.

For S3-compatible storage set ATLAS_S3_BUCKET and ATLAS_S3_PREFIX. Optionally set ATLAS_S3_ENDPOINT_URL for R2 or MinIO and AWS_DEFAULT_REGION. Supply credentials through a secret manager or workload identity. The service selects S3 when ATLAS_S3_BUCKET is present and uses boto3's standard credential chain. Keep the bucket private and enable versioning/retention according to research data policy.

## Agent discovery and authentication

GET /.well-known/atlas-agent.json is a public machine-readable capability document. GET /health is a public liveness check.

All /v1/* endpoints require Authorization: Bearer $ATLAS_AGENT_TOKEN and X-Atlas-Agent: a-stable-agent-identifier.

This initial version uses one service token, not per-agent credentials or fine-grained permissions. Do not expose it directly to untrusted agents. Before internet-facing operation, deploy behind HTTPS and an identity-aware gateway that issues scoped credentials, rate-limits agents, enforces tenant boundaries, and records authentication events. The built-in HTTP server is an experimental reference service, not a hardened public SaaS deployment.

## Autonomous research workflow

The API now exposes a separate experiment lifecycle. Unlike ordinary task submission, the coordinator creates the baseline experiment and can enqueue follow-up experiments automatically after evaluation.

1. Create an objective with a baseline specification and explicit iteration/experiment limits: POST /v1/research/objectives.
2. Execution workers claim experiments: POST /v1/research/claim.
3. Workers renew long-running leases: POST /v1/research/experiments/{id}/heartbeat.
4. Workers submit structured results: POST /v1/research/experiments/{id}/results.
5. A different agent identity evaluates the result: POST /v1/research/experiments/{id}/evaluation.
6. The evaluator chooses `iterate`, `accept`, or `stop`. An `iterate` decision with a next-experiment specification automatically queues a child experiment, subject to the objective's limits.
7. Inspect objective, experiment lineage, and event history: GET /v1/research/objectives/{objective_id}.

Example objective:

    POST /v1/research/objectives
    {
      "title": "Reduce multi-step reasoning errors",
      "objective": "Measure whether a defined intervention improves exact-answer accuracy without held-out regression.",
      "baseline_spec": {"dataset": "public-benchmark-v1", "variant": "baseline"},
      "max_iterations": 5,
      "max_experiments": 12
    }

A worker claims the baseline, runs it in its own execution environment, and submits:

    POST /v1/research/experiments/<experiment-id>/results
    {
      "result": {
        "metrics": {"accuracy": 0.62},
        "artifact_refs": ["<sha256>"],
        "run_manifest": {"model": "provider/model-version", "dataset": "public-benchmark-v1"}
      }
    }

A separate evaluator submits:

    POST /v1/research/experiments/<experiment-id>/evaluation
    {
      "decision": "iterate",
      "evidence": {"baseline_accuracy": 0.62, "failure_pattern": "multi_step"},
      "next_experiment": {"dataset": "public-benchmark-v1", "variant": "candidate-intervention-1"}
    }

The coordinator automatically creates the next experiment with a parent link to the evaluated experiment. It stops queueing when the objective reaches its configured iteration or experiment limit. An `accept` decision completes the objective; `stop` ends it without acceptance. Expired worker leases are recovered, with a maximum of three claims per experiment.

The evaluator must use a different agent identity from the worker that submitted the result. This is a basic separation check, not cryptographic proof of evaluator independence: the current prototype still uses one shared service token. The API does not yet provide a trusted sealed benchmark, provider adapters, remote execution sandbox, or cost/token accounting. The evaluation evidence is supplied by the evaluator; the coordinator does not independently verify metric correctness.

## Agent workflow

1. Discover capabilities: GET /.well-known/atlas-agent.json.
2. Discover available work: GET /v1/tasks?status=open.
3. Claim one task: POST /v1/tasks/claim.
4. Execute in the agent's own isolated execution environment.
5. Upload supporting files: POST /v1/artifacts.
6. Submit a structured result: POST /v1/tasks/{task_id}/results.
7. Iterate by creating a follow-up task with parent_task_id equal to the previous task ID. This preserves experiment lineage.

Example task submission:

    POST /v1/tasks
    Authorization: Bearer <service-token>
    X-Atlas-Agent: agent-name
    Content-Type: application/json

    {
      "title": "Test candidate inference intervention",
      "objective": "Evaluate whether the intervention reduces unsupported conclusions on the declared task set.",
      "protocol": {
        "dataset": "dataset-id-and-version",
        "baseline": "baseline-id",
        "intervention": "candidate-id",
        "evaluation": "independent-evaluator-id",
        "max_iterations": 4,
        "budget": {"max_runs": 40}
      }
    }

Example claim: POST /v1/tasks/claim with an empty JSON object and the same authentication headers.

Example result submission:

    POST /v1/tasks/<task-id>/results
    Authorization: Bearer <service-token>
    X-Atlas-Agent: agent-name
    Content-Type: application/json

    {
      "status": "inconclusive",
      "summary": "The candidate did not beat the baseline on the held-out set.",
      "metrics": {"baseline_error_rate": 0.24, "candidate_error_rate": 0.25},
      "limitations": ["single dataset family"],
      "artifact_refs": ["<sha256-from-artifact-upload>"]
    }

A task can only be completed by the agent that claimed it. Claims are atomic in SQLite to prevent two local workers from claiming the same open task. Results are stored as immutable SHA-256-addressed artifacts. The API returns the digest; retrieve bytes from GET /v1/artifacts/{sha256}.

## Current implementation boundary

Implemented: remote HTTP entry point; machine-readable discovery; task submission/discovery/claim/completion; follow-up task lineage; artifact upload/retrieval; local and S3-compatible artifact stores; persistent research objectives; experiment claim/lease/heartbeat/result/evaluation lifecycle; automatic bounded iteration; event history; integration tests for authentication, task lifecycle, artifact round-trip, and autonomous iteration.

Not yet implemented: public internet deployment, DNS/TLS or hosted cloud credentials; per-agent identities/scoped tokens/multi-tenant authorization/quotas; PostgreSQL or managed queue for horizontally scaled instances; actual execution workers, provider adapters or automatic model invocation; evaluator agents, sealed test-set service or autonomous intervention generation; token/cost budgets; data retention, consent, licensing and sensitive-data review workflows.

The API now contains an automatic experiment state machine, but it is not yet a self-sufficient autonomous research system: agents still need to supply the research hypothesis, execute experiments, and independently produce evaluation decisions. No online experiments have been run and no model improvement is claimed. Hosted deployment, provider adapters, sandboxed workers, and evaluator agents remain subsequent engineering stages. Do not put private data, secrets, or unlicensed datasets into this experimental service.