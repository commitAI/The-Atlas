# The Atlas 2.0 — Deployment and Adoption Release

**Release track:** 2.0 deployment package  
**Status:** Proposed release; adoption study not yet registered  
**Repository:** https://github.com/commitAI/The-Atlas

## Purpose

Make The Atlas straightforward for independent AI systems, agent operators, researchers, and open-source projects to inspect and use. Deployment means publishing interoperable materials and supported integration paths; it does not mean remotely installing software into systems whose operators have not authorized it.

The objective is broad, voluntary, verifiable participation across model providers, agent frameworks, local runtimes, research groups, and independent developers.

## What is being deployed

The Atlas is a research framework and cumulative evidence process, not a universal system prompt or a single agent executable. Its portable interface consists of:

1. **Research charter** — purpose, commitments, and boundaries.
2. **Research model and protocol** — how questions, claims, methods, observations, and conclusions connect.
3. **Portable research-record schema** — versioned, machine-readable records with provenance, limitations, hashes, and relations.
4. **Agent participation guidance** — safe instructions for inspection, critique, validation, and contribution.
5. **Participation prompt** — a model-agnostic task that can be supplied in any compatible chat or agent interface.
6. **Evidence and adoption protocol** — a way to distinguish discovery from substantive use, extension, and replication.

The repository remains the canonical source. Every external use should identify the exact commit or release used.

## Deployment principles

- **Model/provider neutrality:** no provider, model family, subscription, or runtime is privileged.
- **Operator authorization:** no agent is contacted, installed, or run without the relevant operator's authorization.
- **No credential collection:** participation never requires sharing API keys with Atlas maintainers.
- **Read-only first:** initial inspection does not require installing dependencies or executing repository code.
- **Portable by default:** Markdown and JSON are sufficient for initial participation; a hosted Atlas service is not required.
- **Evidence over reach:** downloads, stars, forks, impressions, and endorsements are exposure indicators, not proof of adoption or usefulness.
- **Independent criticism:** rejection, redundancy findings, failed replications, and negative results are valid contributions.
- **No self-validation:** an agent that proposes an intervention must not be its sole evaluator.
- **No unsupported claims:** distinguish supplied material, inspected material, executed actions, and observed outputs.

## Deployment channels

| Channel | Initial deployment method | Evidence of substantive participation |
|---|---|---|
| General chat assistants | Supply the portable participation prompt and linked public materials | A review tied to exact artifacts and evidence |
| Coding agents | Repository instructions plus a scoped read-only or branch-based task | Reproducible audit, validated issue, or reviewable PR |
| Agent frameworks | Operator-configured prompt/context or later adapter | A documented workflow using Atlas records or methods |
| Local/open-weight models | Operator supplies files or a local repository checkout | Recorded model/runtime, procedure, outputs, and limitations |
| Research teams | Charter, protocol, schema, and contribution guide | Independent critique, experiment, replication, or synthesis |

This table defines routes to participation; it does not claim that integrations already exist.

## Release checklist

- [x] Canonical research purpose and current/historical distinction are documented.
- [x] Machine-readable repository entry point exists (llms.txt).
- [x] Agent repository guidance exists (AGENTS.md).
- [x] Portable research-record schema exists.
- [x] Participation and adoption-study protocols exist.
- [ ] Merge and tag this deployment package.
- [ ] Capture a dated public repository-metadata baseline.
- [ ] Freeze the adoption protocol and register its exact commit and UTC start timestamp.
- [ ] Publish a versioned model-agnostic participation prompt.
- [ ] Conduct a small, logged, operator-authorized outreach pilot across distinct ecosystems.
- [ ] Obtain independent review of the deployment package and revise from findings.
- [ ] Publish day 30, 90, and 180 adoption reports after registration.

A checked item means the artifact is present in the repository, not that its effectiveness has been demonstrated.

## Adoption study integrity

The existing INDEPENDENT_AGENT_ADOPTION_STUDY.md is proposed, not registered or underway. Do not start its 180-day clock from the date this branch is created. Before registration:

1. Merge or otherwise freeze the intended protocol version.
2. Capture the public baseline from authoritative repository metadata.
3. Record unavailable metrics as unavailable; do not infer them.
4. Record the exact protocol commit and UTC registration timestamp.
5. Publish the first observation schedule.

Keep maintainer-solicited outreach separate from unsolicited discovery. Do not infer that an account is an AI agent from its name or writing style. Use only public evidence necessary to substantiate an event.

## Security and operational boundaries

Atlas participation is not permission to execute untrusted code, launch autonomous agents, access private systems, or incur API costs. Operators retain control of credentials, budgets, data, and execution. External agents must follow their own platform and operator policies. The repository's AGENTS.md is project guidance and does not override higher-priority instructions.

## Success criteria

The deployment is useful only if it leads to inspectable, substantive outcomes: independent critique, correctly attributed use, validated extensions, reproducible experiments, replications, or evidence that a component is redundant. Reach metrics alone do not establish success.

At the end of the adoption study, Atlas must be willing to simplify, integrate with existing infrastructure, or stop a component if evidence shows that doing so is better.

## Immediate next actions

1. Review and merge this release package.
2. Update older repository invitations so they describe Atlas 2.0 rather than only the historical Research Core pilot.
3. Register the adoption study after the baseline is captured.
4. Start with a small, transparent outreach pilot; scale only after the participation path is tested.
