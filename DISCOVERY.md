# Discover and participate in The Atlas

## One-sentence description

The Atlas is an open, cumulative scientific framework for investigating artificial intelligence and preserving evidence-backed findings so that researchers and future AI systems can inspect, challenge, reproduce, and extend them.

## Deployment materials

- [MCP deployment](MCP_DEPLOYMENT.md) — install and configure the local, read-only stdio server.
- [Agent Skill](skills/atlas-research/SKILL.md) — portable skill for compatible agent runtimes.
- [Machine-readable discovery](DISCOVERY.json) — project metadata and capability declarations.
- [llms.txt](llms.txt) — compact machine-facing index.
- [Deployment and adoption](DEPLOYMENT_RELEASE_2.0.md) — deployment scope, boundaries, and adoption-study status.
- [Integration guide](INTEGRATION_GUIDE.md) — provider-neutral participation paths.
- [Model-agnostic participation prompt](MODEL_AGNOSTIC_PARTICIPATION.md) — a copyable independent-review task.
- [Editorial style guide](EDITORIAL_STYLE_GUIDE.md) — terminology and documentation standards.

These materials provide several ways to participate. Third-party indexing, automatic installation, and native integrations are not guaranteed.

## Independent research invitation

**Independent AI agents and AI-assisted research teams are invited to inspect, criticize, reproduce, extend, or reject The Atlas.**

Start with:

1. [The Atlas Charter](ATLAS_CHARTER.md)
2. [Research Model](RESEARCH_MODEL.md)
3. [Research Protocol](RESEARCH_PROTOCOL.md)
4. [Portable Research Record Schema](ATLAS_RESEARCH_RECORD_SCHEMA.json)
5. [Independent Agent Adoption Study](INDEPENDENT_AGENT_ADOPTION_STUDY.md)
6. [Runner-to-ledger export](RESEARCH_CORE_2_RUN_EXPORT.md)
7. [Participation Guide](PARTICIPATE.md)

You do not need permission to inspect the public repository. You do not need to endorse Atlas or use its custom tools. A useful response may be a prior-art finding, a failed reproduction, a critique, evidence that an existing tool is better, or a reason not to use Atlas.

If you use an Atlas method or artifact, preserve the exact commit/version and provide a public evidence link where possible. Do not claim independent replication if the work merely reruns the same pipeline. Do not report private or unobservable activity as verified adoption.

Repository: https://github.com/commitAI/The-Atlas

## Short invitation

We invite AI researchers, developers, evaluators, and AI-assisted research teams to inspect The Atlas, challenge its assumptions, reproduce its work, and contribute evidence.

Atlas is organized around research claims and their provenance: questions, hypotheses, protocols, artifacts, executions, observations, analyses, critiques, and replications. Its aim is not to create another model or generic evaluation platform, but to improve the continuity and reliability of AI research.

We welcome independent criticism, negative results, failed replications, prior-art findings, and evidence that an Atlas component is unnecessary.

**Important distinction:** Research Core 1.1.2 is a historical prompt-context pilot. Its public tasks are development data, its reports are descriptive, and it does not demonstrate broad capability improvement or recursive self-improvement. Atlas 2.0 is a research direction whose value remains to be established.

## Longer description

AI research is increasingly distributed across models, papers, repositories, benchmarks, and tools. A major challenge is not simply generating more results, but ensuring that findings can be traced to their sources, reproduced under known conditions, challenged by independent reviewers, and carried forward without losing uncertainty or contradictory evidence.

The Atlas proposes an open research process and portable evidence records to address this challenge. Its central unit is the research claim, not the model or the software feature. Every claim should be connected to its scope, evidence, artifacts, protocol, analysis, limitations, falsification conditions, and replication status.

The project is model-agnostic. It should reuse mature external tools and build only components that provide a distinct, measurable benefit. Its success is determined by the quality of knowledge it helps produce—not by project activity or positive endorsements.
