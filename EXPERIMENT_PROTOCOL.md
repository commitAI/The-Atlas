# Atlas Research Core 1.1.2 — Historical Experiment Protocol

## Aim
Compare observable model verdicts under four prompt conditions: baseline, general task-organization control, Atlas v0.8, and an independent evidence-reasoning framework.

## Outcomes
- Primary development outcome: exact three-way verdict accuracy on the public task bank.
- Secondary: unknown-case overclaim rate, paired-frame verdict-flip rate, response validity, and latency.
- Explanation quality requires blinded human scoring; automated verdict metrics do not evaluate explanation quality.

## Reproduction
1. Use Python 3.10+.
2. Record the exact repository commit.
3. Run `python -m unittest discover -s tests -v`.
4. Run the demo only to verify the pipeline. Demo responses are synthetic.
5. For live inference, configure an authorized OpenAI-compatible Chat Completions endpoint through environment variables.
6. Preserve the SQLite database, raw outputs, provider/model metadata, and all errors.
7. Export the blinded structured verdict and explanation for human review; the trial database retains condition labels for later unblinding. Export the condition key separately and restrict access until scoring is locked.

## Randomization and isolation
Each task-frame-condition-replicate unit is shuffled using the supplied seed. Every task and frame is run under all four conditions. Each request is a separate API call. This does not guarantee provider-side statelessness; use an endpoint that does not carry conversational state between calls.

## Supplemental balanced framing development bank

`balanced_framing_dev_bank.json` is an optional 20-task development bank with neutral, pro-claim, and anti-claim frames. It can be run without changing the current four-condition design by passing `--task-bank balanced_framing_dev_bank.json`. Its labels are provisional, its frames require independent semantic review, and it is public rather than held out. See `BALANCED_FRAMING_PROTOCOL.md` and `TASK_AUDIT.md`. The categorical scoring report is included under `categorical_scoring`; definitions and denominators are in `SCORING_SPEC.md`. These additions remain descriptive and do not add inferential statistics or confirmatory evidence.

## Limitations
The 16 tasks are public development items and have not been independently adjudicated. The general control and alternative framework are approximately character-matched by character count; tokenizer-level matching is not established. All conditions share a minimal evidence-focused task instruction, so baseline means no additional framework, not no instructions. The alternative framework is a credible competitor but has not itself been independently validated. Reports are descriptive and do not include confidence intervals, hypothesis tests, or sample-size justification. This evaluates prompt-context effects only.

## Requirements before confirmatory claims
- Independently author and adjudicate a held-out benchmark.
- Match condition lengths with the actual tokenizer used by each model, or model token count as a covariate.
- Preregister sample size, exclusions, primary analysis, and multiplicity handling.
- Use independent sessions and multiple model families.
- Blind explanation scoring and adjudicate disagreements.
- Report model/provider versions, settings, failures, exclusions, and deviations.
- Replicate independently.

## Non-claims
This software does not establish general intelligence, internal reasoning mechanisms, consciousness, sentience, autonomy, or persistent model change.
