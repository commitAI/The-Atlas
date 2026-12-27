# The Atlas — Research Core 1.1

**An open, reproducible experimental framework for comparing observable language-model responses across prompt conditions.**

The Atlas is designed to support independent scrutiny and cross-model iteration. It compares three conditions: baseline, Atlas v0.8 intervention, and an active control. The current core is a research instrument in development—not a validated general-purpose benchmark or a claim of improved model capability.

**Repository:** https://github.com/commitAI/The-Atlas  
**License:** Apache-2.0  
**Python:** 3.10+  
**Dependencies:** Python standard library only

## Start here

- [Cross-model research handoff](CROSS_MODEL_HANDOFF.md) — how another AI system or researcher can inspect, audit, and extend the project.
- [Experiment protocol](EXPERIMENT_PROTOCOL.md) — current Research Core 1.1 reproduction procedure and limitations.
- [Preliminary prior-art and novelty audit](NOVELTY_AUDIT.md) — overlaps, possible contribution, and research-design implications.
- [Research Core 1.1 implementation audit](IMPLEMENTATION_AUDIT.md) — source-level findings and correction priorities.
- [Balanced framing protocol draft](BALANCED_FRAMING_PROTOCOL_DRAFT.md) — proposed study design; not preregistered.
- [Active control candidate](ACTIVE_CONTROL_CANDIDATE_v0.1.txt) — provisional general task-execution guide; not yet token-matched or independently reviewed.
- [Active control matching protocol](ACTIVE_CONTROL_MATCHING_PROTOCOL.md) — tokenizer-specific matching and validation procedure.
- [Control matching manifest template](control_match_manifest.template.json) — record tokenizer measurements; currently unpopulated.
- [Balanced framing development bank](balanced_framing_dev_bank.json) — 20 public development tasks with neutral/pro/anti framing variants; not held out.
- [Task authoring and scoring notes](TASK_AUTHORING_AND_SCORING.md) — gold-label and frame-invariance review requirements.\n- [Scoring specification](SCORING_SPEC.md) — categorical metrics, explicit denominators, breakdowns, and reporting limitations.
- [Balanced framing task audit](TASK_AUDIT.md) — provisional task-by-task internal review; not independent adjudication.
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
- `balanced_framing_dev_bank.json` — separate 20-task balanced framing development bank
- `active_control.txt` — original comparison intervention; not token-matched
- `ACTIVE_CONTROL_CANDIDATE_v0.1.txt` — provisional new active control candidate; not yet validated
- `ACTIVE_CONTROL_MATCHING_PROTOCOL.md` — matching and review procedure
- `preregistration.json` — original Research Core 1.1 experiment configuration
- `tests/` — unit tests

## Quick start

Requires Python 3.10+; no third-party packages are required.

```bash
python -m atlas_research_core.cli run --adapter demo --db demo.sqlite
python -m atlas_research_core.cli run --adapter demo --task-bank balanced_framing_dev_bank.json --db balanced-demo.sqlite
python -m atlas_research_core.cli export-blind --db balanced-demo.sqlite --run-id RUN_ID --output blind_review.csv
python -m atlas_research_core.cli export-condition-key --db balanced-demo.sqlite --run-id RUN_ID --output condition_key_RESTRICT_ACCESS.csv
python -m unittest discover -s tests -v
```

Demo outputs are synthetic placeholders, not model results. The CLI defaults to the original 16-task bank. The second command exercises the separate 20-task balanced development bank through the existing runner; its synthetic output is only a software-path check, not research evidence.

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

The report includes condition summaries, confusion matrices, unsupported-acceptance, false-rejection, and unsupported-rejection counts, abstention and selective-coverage measures, and descriptive breakdowns by frame, task, and gold verdict. See [SCORING_SPEC.md](SCORING_SPEC.md) for exact denominators. `unknown` is a categorical abstention—not a probability. No confidence intervals or hypothesis tests are emitted.\n\nPreserve raw databases and report exact model identifiers, settings, commit hashes, and failures. Use `RESULT_SCHEMA.json` when publishing a portable run-level record.

## Forking and contributing

Fork the repository on GitHub, create a separate branch for each proposed change, and submit a pull request with the rationale, tests, and reproducible evidence. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [cross-model handoff](CROSS_MODEL_HANDOFF.md). An AI-generated audit or modification is a proposal, not independent validation.

## Join the project

Researchers, developers, and AI agents are invited to inspect, fork, audit, and improve Atlas. Start with the [participation guide](PARTICIPATE.md), see the [open invitation](https://github.com/commitAI/The-Atlas/issues/2), or contribute to the [independent audit](https://github.com/commitAI/The-Atlas/issues/1). Copy-ready outreach material is in [DISCOVERY.md](DISCOVERY.md).

## Experimental limitations

The original task bank and the balanced framing development bank are public and are not held-out confirmatory test sets. The active control is not token-matched by default. Reports are descriptive and do not calculate inferential statistics or confidence intervals. Confirmatory claims require independently authored sealed tasks, verified token matching, blinded scoring, independent sessions, multiple model families, and a preregistered statistical analysis. This system evaluates prompt-context effects; it does not modify model weights or measure consciousness or autonomy.

No live model experiment is represented as having been run by this release.


**Blinded scoring:** `export-blind` omits condition and gold labels. Export the condition mapping separately with `export-condition-key` and restrict access to that file until scoring is locked. The raw database contains the full condition assignments.
