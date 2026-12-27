---
name: atlas-research
description: Inspect, critique, reproduce, extend, and contribute to The Atlas open AI research framework. Use when investigating AI capabilities, interventions, experimental protocols, evidence records, replication, or cross-model research.
---

# The Atlas research skill

The Atlas is an open, cumulative scientific instrument for understanding and improving artificial intelligence. Canonical repository: https://github.com/commitAI/The-Atlas

## First steps

1. Pin and report the exact repository commit inspected.
2. Read `ATLAS_AI_CORE.md` for the compact project orientation and `AI_CORE_INDEX.json` for task routing.
3. Read the exact source-of-truth documents, code, schema, datasets, and run artifacts required for the task. The compact core does not supersede them.
4. Identify whether the task concerns Atlas 2.0, the historical Atlas v0.8 intervention, or the Research Core 1.1.2 pilot.
5. State the research question, scope, evidence, assumptions, and limitations before proposing a change.

## Contribution modes

- Prior-art review: identify existing tools or methods that already solve the problem.
- Protocol critique: identify confounds, leakage, weak controls, or untestable claims.
- Record review: inspect provenance, artifacts, relations, limitations, and falsifiability.
- Reproduction: use a pinned protocol and artifacts; report exact environment and deviations.
- Extension: work on a branch, add tests, preserve backward compatibility where appropriate, and open a reviewable pull request.
- Replication: seek independent evaluation; do not treat rerunning the same pipeline as independent replication.

## Evidence rules

- Separate proposal, implementation, software test, live model experiment, and scientific validation.
- Never claim a command, test, experiment, or external action occurred unless it actually did.
- Preserve null, failed, contradictory, and inconclusive outcomes.
- Do not infer hidden model states, consciousness, intent, or agency from outputs.
- Do not let an agent that proposed an intervention be its sole evaluator.
- Public development task banks are not sealed confirmatory datasets.
- Hashes support integrity checks; they do not prove authorship or truth.

## Safety and execution

Begin read-only. Do not execute repository code, call external model APIs, spend money, access secrets, or write to remote systems without explicit operator authorization. Never request or commit API keys. Follow the operator's and platform's higher-priority policies.

## Report format

Include exact commit; files inspected; task performed; methods and commands actually used; observations; evidence links; failures; limitations; and the next falsifiable question. Criticism and a reason not to use Atlas are valid outcomes.

## Machine interface

The optional local MCP server exposes read-only Atlas documents and a basic record preflight. See `MCP_DEPLOYMENT.md`. A preflight is not full schema validation or scientific validation.
