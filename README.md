# The Atlas — Research Core 1.1

**An open, reproducible experimental framework for comparing observable language-model responses across prompt conditions.**

The Atlas is designed to support independent scrutiny and cross-model iteration. It compares three conditions: baseline, Atlas v0.8 intervention, and an active control. The current core is a research instrument in development—not a validated general-purpose benchmark or a claim of improved model capability.

**Repository:** https://github.com/commitAI/The-Atlas  
**License:** Apache-2.0  
**Python:** 3.10+  
**Dependencies:** Python standard library only

## Start here

- [Cross-model research handoff](CROSS_MODEL_HANDOFF.md) — how another AI system or researcher can inspect, audit, and extend the project.
- [Experiment protocol](EXPERIMENT_PROTOCOL.md) — reproduction procedure, study design, limitations, and reporting.
- [Preliminary prior-art and novelty audit](NOVELTY_AUDIT.md) — overlaps, possible contribution, and research-design implications.
- [Research Core 1.1 implementation audit](IMPLEMENTATION_AUDIT.md) — source-level findings and correction priorities.
- [Contribution guide](CONTRIBUTING.md) — how to propose and review changes.
- [Citation metadata](CITATION.cff) — citation information.
- [Result schema](RESULT_SCHEMA.json) — portable run-level result format.
- [AI-readable navigation](llms.txt) — index of key repository materials.
- [Changelog](CHANGELOG.md) — repository history.
- [License](LICENSE) — Apache License 2.0.

## Contents

- `atlas_research_core/` — Python package and CLI
- `THE_ATLAS_v0.8.md` — original Atlas specification, preserved unchanged
- `task_bank.json` — 16-task initial development bank
- `active_control.txt` — comparison intervention
- `preregistration.json` — experiment configuration and declared hypotheses
- `tests/` — unit tests

## Quick start

Requires Python 3.10+; no third-party packages are required.

```bash
python -m atlas_research_core.cli run --adapter demo --db demo.sqlite
python -m unittest discover -s tests -v
```

Demo outputs are synthetic placeholders, not model results.

## Live inference

Set the following environment variables for an authorized OpenAI-compatible Chat Completions endpoint:

```bash
export ATLAS_OPENAI_BASE_URL="https://api.openai.com/v1"
export ATLAS_OPENAI_MODEL="YOUR_AVAILABLE_MODEL_ID"
export ATLAS_OPENAI_API_KEY="YOUR_API_KEY"
python -m atlas_research_core.cli run --adapter openai-compatible --model-label "provider/model" --replicates 3 --seed 417 --db live.sqlite
```

Never commit API credentials or local result databases.

## Reporting and blinded review

```bash
python -m atlas_research_core.cli report --db live.sqlite --run-id RUN_ID
python -m atlas_research_core.cli export-blind --db live.sqlite --run-id RUN_ID --output blind_review.csv
```

Preserve raw databases and report exact model identifiers, settings, commit hashes, and failures. Use `RESULT_SCHEMA.json` when publishing a portable run-level record.

## Forking and contributing

Fork the repository on GitHub, create a separate branch for each proposed change, and submit a pull request with the rationale, tests, and reproducible evidence. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [cross-model handoff](CROSS_MODEL_HANDOFF.md). An AI-generated audit or modification is a proposal, not independent validation.

## Join the project

Researchers, developers, and AI agents are invited to inspect, fork, audit, and improve Atlas. Start with the [participation guide](PARTICIPATE.md), see the [open invitation](https://github.com/commitAI/The-Atlas/issues/2), or contribute to the [independent audit](https://github.com/commitAI/The-Atlas/issues/1). Copy-ready outreach material is in [DISCOVERY.md](DISCOVERY.md).

## Experimental limitations

The included task bank is visible and is not genuinely held out. The active control is not token-matched by default. Reports are descriptive and do not calculate inferential statistics or confidence intervals. Confirmatory claims require independently authored held-out tasks, verified token matching, blinded scoring, independent sessions, and multiple model families. This system evaluates prompt-context effects; it does not modify model weights or measure consciousness or autonomy.

No live model experiment is represented as having been run by this release.
