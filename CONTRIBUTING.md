# Contributing to The Atlas

Contributions should improve the executable research system or the evidence it preserves. The primary contributors are agents and software modules; human review remains available but is not a prerequisite for every local operation.

## Source of truth

Use this order:

1. Machine-readable discovery: `DISCOVERY.json`.
2. Executable contracts: MCP tools, HTTP API, provider protocol, schemas.
3. Implementation and automated tests.
4. Immutable experiment artifacts and evidence records.
5. Concise documentation for orientation.

Do not treat conversation transcripts, prompts, or assistant-written explanations as project artifacts by default.

## Contribution workflow

1. Pin the exact commit and route to the smallest relevant code/schema/test set using `AI_CORE_INDEX.json`.
2. Identify the required capability, evidence gap, interoperability need, or enforceable constraint.
3. Search for existing infrastructure before creating a new runner, benchmark, optimizer, agent framework, or database.
4. Implement the smallest modular change behind a stable interface.
5. Add automated tests that exercise behavior, failure modes, and boundaries.
6. Preserve provenance, raw artifacts, negative results, and historical records.
7. Run the relevant tests and report exact commands and outputs. Static inspection is not execution.
8. Submit a branch/PR; do not modify the default branch directly.

## Acceptance criteria

A change should satisfy at least one:

- Agents can perform a research operation that was previously unavailable.
- Agents can discover or use an existing capability through a stable machine interface.
- Research evidence becomes more reproducible, retrievable, or auditable.
- A scientific, security, privacy, or operational boundary becomes enforceable.
- A mature external system is integrated instead of duplicated.

A README section, architecture diagram, roadmap item, or prompt template alone does not satisfy the acceptance criteria.

## Scientific and operational invariants

- Separate proposal, implementation, software test, live experiment, replication, and scientific validation.
- Preserve failed, null, contradictory, and inconclusive outcomes.
- Keep worker and evaluator credentials/roles separate; a role label is not proof of independent scientific control.
- Keep held-out evaluation data inaccessible to workers.
- Do not execute arbitrary task-supplied code in the API or reference worker.
- Do not expose secrets or commit credentials.
- External inference, network access, protected datasets, and spending require explicit authorization and enforceable limits.
- Do not infer hidden cognition from generated explanations.
- Prefer existing validated libraries and standards when they satisfy the requirement.

## Test and evidence standard

Tests must be executable in CI and should verify observable behavior rather than documentation strings alone. Add regression coverage for concurrency, invalid input, lease expiry, permission boundaries, and artifact integrity where relevant.

Never report a test, experiment, deployment, or external action that did not occur. A passing test establishes only the tested software behavior; it does not establish model improvement or scientific validity.

## Historical assets

Do not silently edit historical interventions, protocols, task banks, preregistrations, raw results, or reports. Add versioned successors and explicit lineage. Archive obsolete human-oriented prompts/templates rather than keeping them in the active agent entry path.
