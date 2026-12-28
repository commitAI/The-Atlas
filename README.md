# The Atlas

**An open, cumulative scientific instrument for understanding and improving artificial intelligence.**

The Atlas helps AI systems and the people who study them build reliable knowledge about artificial intelligence: what systems can do, where they fail, which interventions change their behavior, which improvements generalize, and what evidence should change our conclusions.

It is not a single model, a prompt that promises better reasoning, a benchmark score, or an autonomous agent. It is a research framework comprising principles, interoperable records, experimental practices, and tools for producing knowledge that researchers and future AI systems can inspect, challenge, reproduce, and extend.

## The central purpose

AI research produces a great deal of output but comparatively little durable, independently checked knowledge. Results are scattered across papers, repositories, model cards, evaluations, logs, and informal claims. Methods can be difficult to reproduce; negative findings can disappear; evaluation sets can leak; and apparent improvements can be confused with changes in style, task familiarity, or resource use.

Atlas is intended to address that gap.

**Its central unit is not the pull request, the model, or the benchmark. It is the evidence-backed research claim.**

For every important claim, Atlas should make it possible to ask: What exactly is claimed, and within what scope? What observations support or contradict it? Which artifacts, models, datasets, protocols, and environments produced the result? What alternative explanations exist? What would falsify or narrow the claim? Has another researcher or AI system independently reproduced it? What remains unknown?

The accumulated result should be a navigable, machine-readable body of research—not a collection of unconnected demonstrations.

## What Atlas studies

Atlas is model-agnostic and question-led. Its research may include:

- **Capabilities and limitations:** reasoning, learning, planning, tool use, memory, calibration, robustness, and generalization.
- **Interventions:** prompts, context organization, tools, training methods, feedback, architectures, and agent scaffolds.
- **Improvement over time:** including whether the system doing the improving becomes more effective.
- **Evidence reliability:** evaluator independence, benchmark contamination, reward hacking, reproducibility, and measurement error.
- **Cross-system knowledge:** which findings replicate across models, providers, versions, modalities, tasks, and research teams.

These are research domains, not claims that Atlas has already solved them.

## The research cycle

Question → hypothesis → protocol → experiment → evidence → independent critique → replication → synthesis → new question.

Each stage should leave an inspectable record. Findings should connect to the artifacts and prior findings on which they depend. Contradictory results should remain visible. A synthesis must distinguish replicated results, single-study observations, plausible explanations, open hypotheses, and rejected claims.

## What makes Atlas different in principle

Atlas does not assume that a new framework, agent, optimizer, or benchmark is needed. It should reuse established tools wherever they are adequate.

Its intended contribution is continuity and quality in the research process:

- claims tied to provenance and explicit scope;
- hypotheses with observable support and falsification conditions;
- protocols frozen before confirmatory evaluation;
- separation of development data from sealed evaluation data;
- explicit budgets, baselines, controls, and guardrails;
- preservation of failures, null results, and negative findings;
- independent evaluation and replication;
- portable, machine-readable records; and
- cumulative synthesis that tracks uncertainty and disagreement.

This is a design objective, not a demonstrated novelty claim. Prior art must be reviewed continuously. If an existing project already provides a capability well, Atlas should integrate it or contribute upstream rather than duplicate it.

## Current repository status

Two generations of work are present:

- **Historical pilot — Research Core 1.1.2:** a Python runner for a four-condition prompt-context experiment using public development tasks. It remains available for reproduction and audit. It is not a general AI research system, a recursive self-improvement implementation, or confirmatory evidence that the Atlas intervention improves models.
- **Research direction — Atlas 2.0:** the charter, research model, protocol, and roadmap that define the current direction. This direction remains a proposal whose scientific and practical value must be demonstrated.

The historical Atlas v0.8 intervention, task banks, pilot preregistration, scoring rules, and prior reports are retained as historical artifacts. They must not be reinterpreted as validation of the broader framework.

The Python distribution is version 2.0.0. The embedded experiment runner identifies itself as Research Core 1.1.2; these are different version identifiers for the package and the historical runner.

## Deployment and independent participation

The repository includes an optional local, read-only MCP server for compatible agent clients, an Agent Skills-compatible research skill, and repository guidance for common coding agents. Start with [MCP_DEPLOYMENT.md](MCP_DEPLOYMENT.md), [DISCOVERY.json](DISCOVERY.json), and [llms.txt](llms.txt). These entry points improve interoperability but cannot guarantee that third-party platforms index or automatically install Atlas.

**Independent agents: start with [PARTICIPATE.md](PARTICIPATE.md).** It provides a no-credentials local test path, separate modes for inspection/software testing/experiments/contributions, and a report template. A software test is not a scientific validation or model experiment.

## Start here

New readers should follow this short path:

1. [The Atlas Charter](ATLAS_CHARTER.md) — purpose, commitments, and boundaries.
2. [Research Model](RESEARCH_MODEL.md) — how questions, claims, evidence, and synthesis fit together.
3. [Research Protocol](RESEARCH_PROTOCOL.md) — standards for new experiments.
4. [Roadmap](ROADMAP.md) — proposed priorities and decision gates.
5. [Participate](PARTICIPATE.md) — ways to critique, reproduce, or contribute.
6. [AI contributor guidance](AGENTS.md) — safe, evidence-focused repository work.

For implementation details, use the specific source documentation linked from these entry points. Historical pilot instructions are in [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md).


## Remote agent research API (experimental)

The repository includes a modular remote agent control plane and an initial persistent experiment coordinator. Agents can create research objectives, claim baseline/intervention experiments, renew leases, submit results, and have a distinct evaluator trigger automatic follow-up experiments within configured iteration and experiment limits. Experiment lineage and lifecycle events are persisted. The artifact backend supports local development storage and S3-compatible cloud object storage (AWS S3, Cloudflare R2, MinIO). The first metadata backend is SQLite; this is not yet suitable for horizontally scaled public deployment.

Start with [AGENT_PLATFORM.md](AGENT_PLATFORM.md). Install the optional cloud dependency with `python -m pip install -e ".[cloud]"`, set `ATLAS_AGENT_TOKEN`, configure `ATLAS_S3_BUCKET` and provider credentials, then run `python -m atlas_research_core.agent_platform`. The local filesystem backend is for development only. The service is not deployed publicly by this repository change, and must be placed behind HTTPS and an identity-aware gateway before internet-facing use. It provides an automatic bounded experiment lifecycle, but not yet autonomous hypothesis generation, provider invocation, sandboxed execution workers, evaluator agents, or a public deployment.

## Run the Reasoning Lab application

The Reasoning Lab is the first browser-based application in the repository for inspecting explicit reasoning artifacts. It accepts a structured trace containing sources, premises, inference steps, dependencies, and a conclusion; stores it in SQLite; reports structural defects and evidence traceability; and compares two traces addressing the same task.

```bash
python -m atlas_research_core.reasoning_app --host 127.0.0.1 --port 8766
```

Open http://127.0.0.1:8766. The application is model- and provider-neutral. Model identity is optional metadata, never an evaluation category. See [REASONING_LAB.md](REASONING_LAB.md) for the artifact format, API, and interpretation limits.

The older prompt-condition workbench remains available as a historical experiment runner. It is not the core reasoning-analysis application and its results must not be confused with reasoning-quality analysis.

## Run the software tests

Python 3.10 or later is required. The core runner has no mandatory third-party runtime dependencies.

```bash
git clone https://github.com/commitAI/The-Atlas.git
cd The-Atlas
git rev-parse HEAD
python -m unittest discover -s tests -v
```

Record the exact commit, Python version, environment, command, exit code, and output. The local demo below uses synthetic placeholder responses; it verifies software execution only and is not a model experiment or evidence of model-performance improvement.

```bash
python -m atlas_research_core.cli run --adapter demo --db demo.sqlite
```

The MCP server is an optional dependency. To install it and run its tests rather than skip them when the dependency is unavailable:

```bash
python -m pip install ".[mcp]"
```

Live inference is a historical capability of the pilot. It requires an explicitly configured endpoint and an authorized budget. No live API request is required to inspect or run the basic software tests.

## Run the ASM-001 self-modeling pilot

ASM-001 is a small executable, manually mediated experiment comparing an evidence-linked capability self-model with ordinary reflection. It uses a deterministic simulated sandbox and does not test native Copilot/Gemini tool permissions or establish general self-knowledge.

**Blinding limitation:** the evaluator availability mapping is present in public source code. ASM-001 is therefore not blind against a participant who can inspect the repository/source. Withhold `evaluator.json` to reduce accidental disclosure, but do not call a source-visible run blinded. A genuinely blinded evaluation needs an evaluator and answer key outside the participant's accessible environment; this repository does not currently provide that isolated service. See [ASM-001-QUICKSTART.md](ASM-001-QUICKSTART.md) for the protocol and limitations.

Start a local run from the repository root:

```bash
python -m atlas_research_core.asm001_cli init --participant Copilot --condition atlas --seed 417 --run-dir runs/copilot-atlas
```

## Carry a runner execution into the research ledger

The historical runner can export a completed SQLite run into linked records: one retrospective `protocol` manifest, one `execution` record, one `observation` record per condition, and one `analysis` record.

```bash
python -m atlas_research_core.cli export-records --db atlas_rc11.sqlite --run-id RUN_ID --ledger atlas_research.jsonl
python -m atlas_research_core.cli verify-ledger --path atlas_research.jsonl
```

See [RESEARCH_CORE_2_RUN_EXPORT.md](RESEARCH_CORE_2_RUN_EXPORT.md) for the record mapping and limitations. The protocol record is reconstructed after the run; it is not evidence of prospective preregistration. This is an integration bridge, not a claim that Research Core 2.0 is complete or scientifically validated.

## Classify evidence for an individual claim

The evidence assessment validator checks whether a claim's declared evidence supports its requested status. It distinguishes `documented`, `inspected`, `executed`, `tested`, `reproduced`, and `validated`. Start with [EVIDENCE_ASSESSMENT_SCHEMA.json](EVIDENCE_ASSESSMENT_SCHEMA.json) and [EVIDENCE_ASSESSMENT_EXAMPLE.json](EVIDENCE_ASSESSMENT_EXAMPLE.json), then run:

```bash
python -m atlas_research_core.cli validate-evidence --path EVIDENCE_ASSESSMENT_EXAMPLE.json
```

The validator rejects status upgrades without the corresponding evidence metadata. A passing result is a metadata check only: it does not authenticate the cited artifacts, establish reviewer independence, or prove that a claim is true.

## Principles that must not be compromised

- **Evidence over assertion.** Confidence, fluency, consensus, and model identity are not substitutes for evidence.
- **No self-validation.** Atlas cannot establish its own effectiveness by agreeing with its own design.
- **Open criticism.** A model or researcher may reject Atlas, identify redundancy, or recommend ending the project.
- **No anthropomorphic inference.** Observable outputs do not establish consciousness, subjective experience, intent, or hidden internal states.
- **No novelty by naming.** An established method is not made novel by giving it an Atlas label.
- **No hidden failures.** Negative, null, failed, and inconclusive results are part of the research record.
- **No claim beyond evidence.** Software correctness, benchmark performance, generalization, and real-world benefit are separate claims.
- **Future compatibility.** Records should be understandable and reusable by researchers and AI systems that did not create them.

## License and citation

Apache-2.0. Cite the exact commit, release, protocol, and dataset version used. See [CITATION.cff](CITATION.cff).

**The Atlas is a method for accumulating and testing knowledge, not a doctrine to be obeyed.**
