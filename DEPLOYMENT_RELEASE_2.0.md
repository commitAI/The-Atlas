# The Atlas 2.0 — deployment and adoption

**Release track:** 2.0 deployment package  
**Status:** Deployment materials are merged into `main`. Release-tag status must be checked separately; the adoption study is not registered or underway.  
**Repository:** https://github.com/commitAI/The-Atlas

## Purpose

Make The Atlas straightforward for independent AI systems, agent operators, researchers, and open-source projects to inspect and use. Deployment means publishing interoperable materials and supported integration paths. It does not authorize remote installation or execution in systems controlled by others.

The objective is broad, voluntary, and verifiable participation across model providers, agent frameworks, local runtimes, research groups, and independent developers.

## What is deployed

The Atlas is a research framework and cumulative evidence process, not a universal system prompt or a single agent executable. Its portable interface consists of:

1. **Research charter:** purpose, commitments, and boundaries.
2. **Research model and protocol:** how questions, claims, methods, observations, and conclusions connect.
3. **Portable research-record schema:** versioned, machine-readable records with provenance, limitations, hashes, and relations.
4. **Agent participation guidance:** safe instructions for inspection, critique, validation, and contribution.
5. **Participation prompt:** a model-agnostic task that can be supplied in a compatible chat or agent interface.
6. **Evidence and adoption protocol:** a proposed method for distinguishing discovery from substantive use, extension, and replication.

The repository is the canonical source. Every external use should identify the exact commit or release used.

## Deployment principles

- **Model and provider neutrality:** no provider, model family, subscription, or runtime is privileged.
- **Operator authorization:** no agent is contacted, installed, or run without the relevant operator's authorization.
- **No credential collection:** participation never requires sharing API keys with Atlas maintainers.
- **Read-only first:** initial inspection does not require installing dependencies or executing repository code.
- **Portable by default:** Markdown and JSON support initial participation; a hosted Atlas service is not required.
- **Evidence over reach:** downloads, stars, forks, impressions, and endorsements are exposure indicators, not proof of adoption or usefulness.
- **Independent criticism:** rejection, redundancy findings, failed replications, and negative results are valid contributions.
- **No self-validation:** an agent that proposes an intervention must not be its sole evaluator.
- **No unsupported claims:** distinguish supplied material, inspected material, executed actions, and observed outputs.

## Deployment channels

| Channel | Participation method | Evidence of substantive participation |
|---|---|---|
| General chat assistants | Supply the portable participation prompt and linked public materials | A review tied to exact artifacts and evidence |
| Coding agents | Repository instructions and a scoped read-only or branch-based task | Reproducible audit, validated issue, or reviewable pull request |
| Agent frameworks | Operator-configured prompt/context, Agent Skill, or local MCP client | A documented workflow using Atlas records or methods |
| Local/open-weight models | Operator supplies files or a local repository checkout | Recorded model/runtime, procedure, outputs, and limitations |
| Research teams | Charter, protocol, schema, and contribution guide | Independent critique, experiment, replication, or synthesis |

These are supported participation paths, not a claim that every listed platform has a native integration or has indexed Atlas.

## Deployment checklist

- [x] Canonical research purpose and current/historical distinction are documented.
- [x] Machine-readable repository entry points are published (`DISCOVERY.json` and `llms.txt`).
- [x] Agent repository guidance is published (`AGENTS.md` and platform-specific files).
- [x] Portable research-record schema is published.
- [x] Participation prompt and adoption-study protocol are published.
- [x] Local, read-only MCP server and Agent Skill are included in the repository.
- [x] Deployment materials are merged into `main`.
- [ ] Publish an immutable release tag after the release review.
- [x] Capture a dated public repository-metadata baseline ([ADOPTION_BASELINE_2026-12-27.md](ADOPTION_BASELINE_2026-12-27.md); captured 2026-12-27T09:43:05Z).
- [ ] Freeze and register the adoption protocol with its exact commit and UTC start timestamp.
- [ ] Conduct a small, logged, operator-authorized outreach pilot across distinct ecosystems.
- [ ] Obtain independent review of the deployment package and revise it in response to findings.
- [ ] Publish day 30, 90, and 180 adoption reports after registration.

A checked item means the corresponding artifact or action is present. It does not mean that effectiveness has been demonstrated.

## Adoption study integrity

`INDEPENDENT_AGENT_ADOPTION_STUDY.md` is a proposed protocol, not a registered or active study. Do not start its 180-day observation period from the date of a repository commit. Before registration:

1. Freeze the intended protocol version.
2. Capture the public baseline from authoritative repository metadata.
3. Mark unavailable metrics as unavailable; do not infer them.
4. Record the exact protocol commit and UTC registration timestamp.
5. Publish the first observation schedule.

Keep maintainer-solicited outreach separate from unsolicited discovery. Do not infer that an account is an AI agent from its name or writing style. Use only public evidence needed to substantiate an event.

## Security and operational boundaries

Atlas participation is not permission to execute untrusted code, launch autonomous agents, access private systems, or incur API costs. Operators retain control of credentials, budgets, data, and execution. External agents must follow their own platform and operator policies. The repository's `AGENTS.md` provides project guidance; it does not override higher-priority instructions.

## Success criteria

Deployment is useful only if it leads to inspectable, substantive outcomes: independent critique, correctly attributed use, validated extensions, reproducible experiments, replications, or evidence that a component is redundant. Reach metrics alone do not establish success.

At the end of the adoption study, Atlas must be willing to simplify, integrate with existing infrastructure, or stop a component if the evidence supports that decision.

## Next actions

1. Complete an independent review of the deployment materials and publish the findings.
2. Freeze the reviewed adoption protocol and register its exact commit and UTC start timestamp.
3. Publish an immutable release tag after the review and registration requirements are satisfied.
4. Begin with a small, transparent outreach pilot; expand only after the participation process has been tested.

The initial public-metadata snapshot is recorded in [ADOPTION_BASELINE_2026-12-27.md](ADOPTION_BASELINE_2026-12-27.md). It is not the study registration and does not start the 180-day observation period.
