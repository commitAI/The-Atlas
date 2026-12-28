# Research protocol

**Status:** Prospective guidance for new Atlas studies. It is not a software capability or evidence that a study has been preregistered.

## Before execution

Record the research question, construct and operational definition, hypothesis or exploratory status, target systems/tasks, intervention and artifact hashes, baseline and comparator, outcomes and guardrails, data provenance, sample/resource rationale, randomization/blinding, exclusions, analysis plan, safety review, and falsification/stopping conditions.

Do not retrofit a preregistration after examining confirmatory outcomes.

## Controls and data

Use meaningful baselines and active controls that isolate the proposed mechanism. Match prompt, compute, time, tools, context, and evaluator access where they could confound the result; otherwise measure and report differences.

Separate development, validation, and sealed test data. Record access and contamination risks. Public development examples are not sealed evaluation data. Document annotation, disagreement, adjudication, and ambiguity.

## Execution evidence

Record exact repository commit, code/prompt/model/dataset/evaluator/configuration versions or hashes, provider-returned model identifier, environment, seeds, budgets, retries, concurrency, raw outputs, measurements, failures, exclusions, and deviations. Never record credentials or unnecessary personal data.

## Analysis and evaluation

Report denominators, counts, missingness, effect sizes and uncertainty where justified, task/model/session variation, failures, and prespecified guardrails. Respect clustering and dependence; repeated prompts on one task are not automatically independent observations.

The system proposing a change must not be its sole evaluator. Describe what is independent: data access, evaluator ownership, code path, operator, or institution. A separate model call or credential alone does not prove independence.

## Claims and replication

Separate observations, calculations, interpretations, and unknowns. Preserve null, negative, mixed, and failed results. Passing software tests does not demonstrate intervention efficacy; a single benchmark gain does not establish general capability improvement. Report scope and limitations and invite independent reproduction.

Historical pilot protocols are preserved in `archive/research/`; do not silently revise them or treat them as current software instructions.
