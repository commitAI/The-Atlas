# Atlas deployment status

**Status:** Experimental agent-operated reference implementation. This file records deployment boundaries; it does not claim that a public service has been launched.

## Implemented

- Authenticated HTTP API and machine-readable discovery.
- MCP tools for bounded research lifecycle operations.
- SQLite coordinator for objectives, experiment leases, results, evaluation transitions, lineage, and events.
- Prompt-only worker CLI.
- Provider protocol with synthetic and OpenAI-compatible adapters plus plugin entry points.
- Content-addressed local and optional S3-compatible artifact storage.
- Per-agent bearer credentials with coordinator/worker/evaluator/reader role checks.
- CI coverage for the research core and worker execution.

## Not deployed

- No public hosted Atlas API or remote MCP service.
- No managed PostgreSQL database or multi-host queue.
- No horizontally scalable worker fleet.
- No sandboxed arbitrary-code execution.
- No autonomous hypothesis generation.
- No trusted independent evaluator service or sealed benchmark custody.
- No provider token/cost accounting or enforceable spend budget.
- No tenant isolation, full production identity system, or public-service security review.
- No verified claim that Atlas improves AI systems.

## Before internet-facing deployment

1. Replace SQLite with a supported shared database and transactional queue.
2. Use a production identity provider and scoped credentials; add rate limits and audit logs.
3. Deploy API behind HTTPS and an identity-aware gateway.
4. Enforce worker sandboxing and egress restrictions for any non-prompt task type.
5. Add budget and provider-usage accounting with hard stops.
6. Establish independent evaluator custody and sealed benchmark access controls.
7. Add object-store encryption, retention, access policy, and recovery procedures.
8. Perform security review, load tests, and disaster-recovery tests.
9. Publish deployment manifests and a release only after these controls are implemented and verified.

For the current local operating procedure, see [AGENT_PLATFORM.md](AGENT_PLATFORM.md). For MCP, see [MCP_DEPLOYMENT.md](MCP_DEPLOYMENT.md).
