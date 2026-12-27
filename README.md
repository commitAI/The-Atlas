# The Atlas — Research Core 1.1.2 (historical pilot)

**Historical description:** An open experimental harness for comparing observable language-model responses under four prompt conditions.

This is a development/pilot instrument, not a validated benchmark and not evidence that Atlas improves model capability.

## Current architecture direction

The project is investigating a reduction of duplicated infrastructure. Research Core 1.1.2 remains available to reproduce the historical prompt-context experiment; it is **not** being presented as the implementation of recursive AI self-improvement or as the target architecture for future Atlas work.

The current proposal is to reuse established evaluation and optimization systems where they meet the requirement, rather than maintain parallel Atlas implementations. No replacement framework has yet been adopted, and no historical code or data has been removed.

See:
- `ARCHITECTURE_REDUCTION_AND_PRIOR_ART_1.0.md` — current architecture-reduction proposal and prior-art register.
- `ATLAS_V0.8_OPERATOR_REDUNDANCY_MAP.md` — component-level overlap assessment for the v0.8 operator set.
- `INSPECT_MIGRATION_ASSESSMENT_0.1.md` — source-level migration assessment; no replacement has yet been adopted.
- [Merged PR #14](https://github.com/commitAI/The-Atlas/pull/14) — architecture reduction and prior-art review.

The only provisional research direction is to test whether a lean protocol can add measurable reliability to claims of AI self-improvement under independent, repeated, leakage-resistant evaluation. This is not yet a novelty claim. Direct comparisons with AIDE², Darwin Gödel Machine, RSI-Compass, EvalResearchBench, GEPA and related work are required.

## Historical four-condition experiment

1. **Baseline:** shared minimal evidence-focused task instruction, no added framework.
2. **General task-organization control:** approximately character-matched to Atlas and the alternative framework. Tokenizer-level matching is not established.
3. **Atlas:** full v0.8 candidate framework.
4. **Alternative framework:** an independent, structured evidence-reasoning method.

## Reproduce the historical pilot

Python 3.10+, standard library only:

```bash
python -m unittest discover -s tests -v
python -m atlas_research_core.cli run --adapter demo --db demo.sqlite
```

Demo outputs are synthetic placeholders, not model results.

## Historical live inference

Configure an authorized OpenAI-compatible Chat Completions endpoint locally:

```bash
export ATLAS_OPENAI_BASE_URL="https://api.openai.com/v1"
export ATLAS_OPENAI_MODEL="YOUR_AVAILABLE_MODEL_ID"
export ATLAS_OPENAI_API_KEY="YOUR_API_KEY"
python -m atlas_research_core.cli run --adapter openai-compatible --model-label "provider/model" --replicates 3 --seed 417 --db live.sqlite
```

Never commit credentials or local databases. The adapter uses temperature 0 and requests JSON mode; provider compatibility may vary. Actual returned model ID, usage, request ID, and finish reason are retained when supplied by the endpoint.

## Historical reports

```bash
python -m atlas_research_core.cli report --db live.sqlite --run-id RUN_ID
python -m atlas_research_core.cli export-blind --db live.sqlite --run-id RUN_ID --output blind_review.csv
python -m atlas_research_core.cli export-condition-key --db live.sqlite --run-id RUN_ID --output condition_key.csv
```

Reports include verdict accuracy, unknown-case overclaiming, paired-frame verdict flips, validity, and latency. Metrics are descriptive only. Each run records a canonical schedule hash and adapter metadata; provider usage is retained both raw and as normalized input/output token counts. The blinded review export contains evidence, frame text, claim, and model response, but omits condition, gold label, task ID, and frame ID. Keep the separate condition-key file restricted until blinded review is locked.

## Historical research materials

- `THE_ATLAS_v0.8.md` — original framework, preserved as the intervention.
- `task_bank.json` — public 16-task development bank with category labels.
- `length_matched_control.txt` — general task-organization control.
- `alternative_framework.txt` — independent competing reasoning method.
- `EXPERIMENT_PROTOCOL.md` — reproduction and limitations.
- `preregistration.json` — pilot hypotheses, outcomes, and exclusions.
- `RESEARCH_CORE_1.1.1_AUDIT.md` — corrections and unresolved validity requirements.
- `balanced_framing_dev_bank.json` and `BALANCED_FRAMING_PROTOCOL.md` — supplemental 20-task, three-frame development bank; not held out.
- `SCORING_SPEC.md` — categorical scoring definitions and denominators.
- `ACTIVE_CONTROL_MATCHING_PROTOCOL.md` and `ACTIVE_CONTROL_CANDIDATE_v0.1.txt` — unvalidated candidate control and tokenizer-specific matching procedure.
- `TASK_AUDIT.md`, `TASK_AUTHORING_AND_SCORING.md`, and `NOVELTY_AUDIT.md` — carried-forward task review, annotation guidance, and preliminary prior-art assessment.
- `PR3_IMPLEMENTATION_AUDIT_HISTORICAL.md` — historical three-condition audit, explicitly not an audit of current main.

Run the supplemental balanced framing development bank separately with `--task-bank balanced_framing_dev_bank.json`. This does not change the default `task_bank.json` or the four experimental conditions. The bank has 20 public synthetic tasks, three evidence-invariant frame variants, and provisional labels; it is not held out or independently adjudicated.

## Limitations

The task bank is small, public, and not independently adjudicated. The control and alternative are approximately character-matched, not tokenizer-matched. The baseline shares an evidence-focused task instruction. The report does not compute inferential statistics or confidence intervals. The experiment measures prompt-context effects only; it does not change model weights or establish internal mechanisms, consciousness, or autonomy.

No live model results are claimed.
