# Atlas Research Core 1.1 — Experiment Protocol

## Purpose

Compare model responses under three prompt conditions:

1. `baseline`: task and framing without an added intervention.
2. `atlas`: task and framing with the Atlas v0.8 text.
3. `active_control`: task and framing with the active-control text.

The current task asks for a verdict supported by the evidence, contradicted by the evidence, or unknown. The runner measures response validity, verdict accuracy against the task-bank labels, and latency. These are task-specific observations, not a general measure of intelligence or reasoning.

## Reproduction

1. Use Python 3.10 or later.
2. Clone or fork this repository and record the exact commit SHA.
3. Install no additional dependencies for the core runner.
4. Run the unit tests: `python -m unittest discover -s tests -v`.
5. Run the deterministic demo: `python -m atlas_research_core.cli run --adapter demo --db demo.sqlite`.
6. For live inference, use an authorized OpenAI-compatible Chat Completions endpoint and set credentials through environment variables. Never commit keys.
7. Record provider, exact model identifier, endpoint/API compatibility details, date, seed, replicate count, and any inference settings available from the provider.
8. Preserve the SQLite database and export the descriptive report and blinded review data. The `export-blind` output omits condition and gold labels. Export the mapping separately with `export-condition-key`; restrict access to that key until scoring is locked. The raw SQLite database remains unblinded and must be access-controlled.

## Design and interpretation

The runner randomizes task/frame/condition scheduling using the supplied seed. It records hashes of the intervention, active control, task bank, preregistration, and prompts. It executes every condition for each task, frame, and replicate.

The supplied task bank is public and is a development set, not a held-out confirmatory set. The active control is not guaranteed to be token-matched to the Atlas intervention. The current report is descriptive; it does not provide confidence intervals, hypothesis tests, or causal identification. The runner does not by itself establish that a prompt effect generalizes across models, providers, tasks, or sessions.

## Minimum requirements for a stronger confirmatory study

- Preregister hypotheses, exclusions, primary outcomes, and analysis before inspecting confirmatory results.
- Use independently authored, held-out tasks not present in this repository.
- Match intervention and control length/token budgets and document the tokenizer or measurement method.
- Use multiple independent sessions and more than one model family.
- Blind scoring where feasible; preserve raw outputs and scoring decisions.
- Report all runs, failures, invalid responses, exclusions, and deviations.
- Use appropriate uncertainty estimates and statistical analyses, with an analysis plan specified in advance.
- Have an independent party reproduce the result before making strong claims.

## Required reporting

Use `RESULT_SCHEMA.json` as the common interchange format. Include exact commit SHA, task-bank version/hash, intervention and control hashes, model/provider, run settings, trial counts, invalid/error counts, and the complete condition-level results. Clearly label synthetic demo outputs as synthetic.

## Non-claims

This protocol evaluates observable responses under specified prompt conditions. It does not modify model weights, establish internal mechanisms, or measure consciousness, sentience, autonomy, or subjective experience.
