# Research Core 1.1.1 — correction and audit note

This patch corrects implementation gaps found during an independent repository review. It does not establish scientific validity.

## Corrections
- Expanded the runner from three to four conditions: baseline, general task-organization control, Atlas, and an independently specified evidence-reasoning alternative.
- Added returned model identifier, provider request ID, finish reason, usage, category, gold verdict, and richer run metadata to trial records where the endpoint supplies them.
- Added unknown-case overclaim and paired-frame verdict-flip metrics.
- Added validation for duplicate task IDs, invalid labels, and duplicate/missing frame IDs.
- Added an explicit tokenizer-matching caveat. Character counts are recorded; character equality is not token equality.
- Updated the CLI and tests for the four-condition design.

## Limitations that remain
1. The public 16-item task bank is a development bank, not a held-out benchmark.
2. Task labels have not been independently adjudicated by blinded reviewers.
3. The control is a general task-organization guide, not a proven token-matched placebo. The runner records character counts only.
4. The baseline still receives a shared evidence-focused task instruction; it is not an uninstructed model baseline.
5. The runner reports descriptive metrics only. It does not estimate confidence intervals, run significance tests, or calculate statistical power.
6. The adapter targets OpenAI-compatible Chat Completions. Some providers may not support JSON response mode or the same metadata fields.
7. The intervention is inserted into the same user message as the task. This is a prompt-context comparison, not a model-weight intervention.
8. No live model experiment is included in this commit.

## Required next research actions
- Independent review and adjudication of every task and gold label.
- A held-out task set authored independently from the Atlas designers.
- Tokenizer-specific length matching for the active control and competing framework.
- A preregistered sample-size and statistical analysis plan based on pilot variability.
- Replication across independent sessions and multiple model families.
- Blinded explanation scoring by reviewers who do not know the condition.

## Interpretation rule
A successful unit-test suite establishes only that the software behaves as tested. It does not establish that Atlas improves reasoning. Demo adapter outputs are synthetic placeholders and must never be pooled with live model data.


## CI check history

The first automated run exposed an incorrect expected-trial-count assertion in the new test suite (the runner correctly produced 256 trials for 16 tasks × 2 frames × 4 conditions × 2 replicates). The test expectation was corrected in commit `eba7e59ff0d11ba8bc62b5d19bcda2df43a29aba`. A fresh GitHub Actions run then passed on the corrected implementation: 4 unit tests passed and the synthetic pipeline smoke test passed (run 52066006163, commit `a94f8abd3546b44d06ae9fe1f9d575676b80ebb4`).
