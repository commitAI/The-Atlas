# The Atlas — Research Core 1.1

A portable, reproducible experimental runner for comparing model responses under three prompt conditions: baseline, Atlas v0.8, and an active control.

## Contents

- `atlas_research_core/` — Python package and CLI
- `THE_ATLAS_v0.8.md` — original Atlas specification, preserved unchanged
- `task_bank.json` — 16-task initial bank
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

## Experimental limitations

The included task bank is visible and is not genuinely held out. The active control is not token-matched by default. Reports are descriptive and do not calculate inferential statistics or confidence intervals. Confirmatory claims require independently authored held-out tasks, verified token matching, blinded scoring, independent sessions, and multiple model families. This system evaluates prompt-context effects; it does not modify model weights or measure consciousness or autonomy.

No live model experiment is represented as having been run by this release.
