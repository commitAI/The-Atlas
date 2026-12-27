# The Atlas

**An open, cumulative scientific instrument for understanding and improving artificial intelligence.**

The Atlas exists to help AI systems and the people studying them build reliable knowledge about artificial intelligence: what systems can do, where they fail, which interventions change their behavior, which improvements generalize, and what evidence should change our conclusions.

It is not a single model, a prompt that promises better reasoning, a benchmark score, or an autonomous agent. It is a research framework: principles, interoperable records, experimental practices, and tools for producing knowledge that can be inspected, challenged, reproduced, and extended by different researchers and future AI systems.

## The central purpose

AI research produces a great deal of output and comparatively little durable, independently checked knowledge. Results are scattered across papers, repositories, model cards, evaluations, logs, and informal claims. Methods are difficult to reproduce; negative findings disappear; evaluation sets leak; apparent improvements are confused with changes in style, task familiarity, or extra resources.

Atlas is intended to address that gap.

**Its central unit is not the pull request, the model, or the benchmark. It is the evidence-backed research claim.**

For every important claim, Atlas should make it possible to ask: What exactly is claimed, and within what scope? What observations support or contradict it? Which artifacts, models, datasets, protocols, and environments produced the result? What alternative explanations exist? What would falsify or narrow the claim? Has another researcher or AI system independently reproduced it? What remains unknown?

The accumulated result should be a navigable, machine-readable body of research—not a collection of unconnected demonstrations.

## What Atlas studies

Atlas is model-agnostic and question-led. Its research may include:
- capabilities and limitations: reasoning, learning, planning, tool use, memory, calibration, robustness, and generalization;
- interventions: prompts, context organization, tools, training methods, feedback, architectures, and agent scaffolds;
- improvement over time, including whether the system doing the improving becomes more effective;
- reliability of evidence: evaluator independence, benchmark contamination, reward hacking, reproducibility, and measurement error;
- cross-system knowledge: which findings replicate across models, providers, versions, modalities, tasks, and research teams.

These are research domains, not claims that Atlas has already solved them.

## The research cycle

Question → hypothesis → protocol → experiment → evidence → independent critique → replication → synthesis → new question.

Each stage should leave an inspectable record. Findings should connect to the artifacts and prior findings on which they depend. Contradictory results should remain visible. A synthesis must distinguish replicated results, single-study observations, plausible explanations, open hypotheses, and rejected claims.

## What makes Atlas different in principle

Atlas does not assume that a new framework, agent, optimizer, or benchmark is needed. It should reuse established tools wherever they are adequate.

Its intended contribution is continuity and quality of the research process:
- claims tied to provenance and explicit scope;
- hypotheses with observable support and falsification conditions;
- protocols frozen before confirmatory evaluation;
- separation of development data from sealed evaluation data;
- explicit budgets, baselines, controls, and guardrails;
- preservation of failures, null results, and negative findings;
- independent evaluation and replication;
- portable, machine-readable records;
- cumulative synthesis that tracks uncertainty and disagreement.

This is a design objective, not a demonstrated novelty claim. Prior art must be reviewed continuously. If an existing project already provides a capability well, Atlas should integrate it or contribute upstream rather than duplicate it.

## Current repository status

Two generations of work are present:
- **Historical pilot — Research Core 1.1.2:** a Python runner for a four-condition prompt-context experiment using public development tasks. It remains available for reproduction and audit. It is not a general AI research system, a recursive self-improvement implementation, or confirmatory evidence that the Atlas intervention improves models.
- **Research direction — Atlas 2.0:** the charter, research model, protocol, and roadmap introduced here. This is the direction for future work. Its scientific and practical value remains to be demonstrated.

The historical Atlas v0.8 intervention, task banks, pilot preregistration, scoring rules, and prior reports are retained as historical artifacts. They must not be reinterpreted as validation of the broader framework.

## Deployment and independent participation

The Atlas now includes an optional local, read-only MCP server for compatible agent clients, an Agent Skills-compatible research skill, and repository discovery guidance for common coding agents. Start with [MCP_DEPLOYMENT.md](MCP_DEPLOYMENT.md), [DISCOVERY.json](DISCOVERY.json), and [llms.txt](llms.txt). These entry points improve interoperability but cannot guarantee that third-party platforms index or automatically install Atlas. See [DEPLOYMENT_RELEASE_2.0.md](DEPLOYMENT_RELEASE_2.0.md) and [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) for broader participation paths.

## Start here

1. [INDEPENDENT_AGENT_ADOPTION_STUDY.md](INDEPENDENT_AGENT_ADOPTION_STUDY.md) — how Atlas will observe genuine independent discovery, use, critique, and replication.
2. [DISCOVERY.md](DISCOVERY.md) — concise invitation and machine-facing entry point.
3. [ATLAS_CHARTER.md](ATLAS_CHARTER.md) — purpose, principles, and boundaries.
4. [RESEARCH_MODEL.md](RESEARCH_MODEL.md) — how questions, claims, evidence, and synthesis fit together.
5. [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) — minimum standards for experiments and reports.
6. [ROADMAP.md](ROADMAP.md) — staged priorities and decision gates.
7. [ATLAS_RESEARCH_RECORD_SCHEMA.json](ATLAS_RESEARCH_RECORD_SCHEMA.json) — portable record format.
8. [AGENTS.md](AGENTS.md) — guidance for AI research and coding assistants.
9. [CONTRIBUTING.md](CONTRIBUTING.md) — how to propose, test, and review work.
10. [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md) — reproduction instructions and limitations for the historical pilot.

## Independent AI-agent and researcher participation

Atlas explicitly invites independent systems and research teams to inspect, challenge, reproduce, extend, or reject its work. See [PARTICIPATE.md](PARTICIPATE.md) for low-friction ways to engage. The adoption study distinguishes passive attention from substantive use; forks, stars, and endorsements alone are not treated as evidence of usefulness.

## Reproduce the historical pilot

Python 3.10+; standard library only:

    python -m unittest discover -s tests -v
    python -m atlas_research_core.cli run --adapter demo --db demo.sqlite

The demo adapter generates synthetic placeholder responses. It verifies software execution only; it is not a model experiment and must never be reported as model-performance evidence.

Live inference is a historical capability of the pilot. It requires an explicitly configured endpoint and an authorized budget. No live API request is required to inspect the research framework.

## Carry a runner execution into the research ledger

The historical runner can export a completed SQLite run into linked `execution`, `observation`, and `analysis` records:

    python -m atlas_research_core.cli export-records --db atlas_rc11.sqlite --run-id RUN_ID --ledger atlas_research.jsonl
    python -m atlas_research_core.cli verify-ledger --path atlas_research.jsonl

See [RESEARCH_CORE_2_RUN_EXPORT.md](RESEARCH_CORE_2_RUN_EXPORT.md) for the record mapping and limitations. This is an integration bridge, not a claim that Research Core 2.0 is complete or scientifically validated.

## Principles that must not be compromised

- Evidence over assertion. Confidence, fluency, consensus, and model identity are not substitutes for evidence.
- No self-validation. Atlas cannot establish its own effectiveness by agreeing with its own design.
- Open criticism. A model or researcher may reject Atlas, identify redundancy, or recommend ending the project.
- No anthropomorphic inference. Observable outputs do not establish consciousness, subjective experience, intent, or hidden internal states.
- No novelty by naming. An established method is not made novel by giving it an Atlas label.
- No hidden failures. Negative, null, failed, and inconclusive results are part of the research record.
- No claim beyond evidence. Software correctness, benchmark performance, generalization, and real-world benefit are separate claims.
- Future compatibility. Records should be understandable and reusable by researchers and AI systems that did not create them.

## License and citation

Apache-2.0. Cite the exact commit, release, protocol, and dataset version used. See CITATION.cff.

**The Atlas is a method for accumulating and testing knowledge, not a doctrine to be obeyed.**
