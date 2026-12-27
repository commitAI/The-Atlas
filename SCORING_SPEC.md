# Scoring specification — descriptive implementation

**Status:** Scoring specification for the historical Research Core 1.1.2 runner, carried forward from 1.1.1. This is a descriptive implementation, not a preregistration.

The public balanced-framing bank remains development-only and is not held out.

## Unit of scoring

Each trial receives one categorical model verdict: `supported`, `contradicted`, or `unknown`.

The task bank supplies the gold verdict. The runner persists the gold verdict in the research database for new trials; it is deliberately excluded from blinded exports.

## Validity and denominators

- **Trials:** all scheduled rows for a condition or subgroup.
- **Response-valid:** model output passed the response schema and contains an allowed verdict.
- **Invalid response:** a scheduled trial without a valid categorical verdict.
- **Scorable:** a response-valid trial with a recognized gold verdict.
- **Unscorable valid response:** a response-valid trial whose gold label is absent (for example, legacy database rows created before gold-label persistence).

Accuracy and the confusion matrix use scorable trials only. Invalid responses are not silently removed from the report: they are counted, and the valid-response rate is reported separately.

## Confusion matrix

Rows are gold labels; columns are predicted labels. All three labels are included, including `unknown`. Accuracy is the sum of the diagonal divided by the total number of scorable trials.

## Error and abstention measures

- **Unsupported acceptance:** predicted `supported` when gold is `contradicted` or `unknown`. The report gives the count and its rate over all scorable trials.
- **False rejection of a supported claim** (also reported as false contradiction): predicted `contradicted` when gold is `supported`. Its denominator is limited to scorable trials whose gold label is `supported`.
- **Unsupported rejection on unknown gold:** predicted `contradicted` when gold is `unknown`. Its denominator is limited to scorable trials whose gold label is `unknown`. This distinguishes an unjustified contradiction from a justified rejection of a supported claim.
- **Abstention rate:** predicted `unknown`, divided by all scorable trials.
- **Non-abstaining coverage:** predicted either `supported` or `contradicted`, divided by all scorable trials.
- **Selective accuracy:** correct non-abstaining predictions divided by all non-abstaining predictions. It is null when there are no non-abstaining predictions.

These measures are deliberately separate. An `unknown` prediction on a decisive task is an incorrect categorical verdict but is also an abstention; it must not be relabelled as a calibrated probability.

## Breakdowns

The report emits condition-level summaries and descriptive breakdowns by frame, task, and gold verdict. It also retains the count of task/replicate/condition groups whose predicted verdict changes across frames.

## What this implementation does not claim

- `unknown` is not a confidence score. The current response schema cannot support a Brier score, expected calibration error (ECE), reliability curve, or probability-calibration claim.
- No confidence intervals or hypothesis tests are emitted. Repeated frames and conditions are clustered within tasks and replicates; ordinary binomial intervals would imply an independence assumption that this design does not justify.
- These descriptive metrics do not establish causal effects, general model capability, or confirmatory evidence. A held-out bank, validated active control, independent scoring, and a preregistered cluster-aware analysis remain necessary.
