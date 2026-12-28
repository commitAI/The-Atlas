# Contributing

Prioritize executable capability, evidence integrity, interoperability, and enforceable scientific or operational boundaries. Documentation-only changes are insufficient unless they correct a material interface, safety, or accuracy defect.

## Workflow

1. Pin the target commit and use `DISCOVERY.json` and `AI_CORE_INDEX.json` to locate the smallest relevant code, schema, and tests.
2. Check for existing libraries and infrastructure before adding a new framework or service.
3. Implement a modular change behind a stable interface.
4. Add tests for normal behavior, failure modes, concurrency, and permission boundaries as applicable.
5. Preserve provenance, raw outputs, negative results, and historical records.
6. Run relevant tests and report exact commands and outcomes. Static inspection is not execution.
7. Submit a branch and pull request; do not write directly to the default branch.

## Invariants

- Separate proposals, software tests, live experiments, replications, and scientific validation.
- Keep worker and evaluator credentials distinct; identity separation alone does not prove evaluator independence.
- Do not expose secrets or execute arbitrary task-supplied code.
- Protect held-out data from workers.
- External inference, network access, protected data, and spending require authorization.
- Preserve failed, null, contradictory, and inconclusive results.
- Hashes establish content integrity, not truth, authorship, or independence.
- Prefer existing validated infrastructure over bespoke duplication.
