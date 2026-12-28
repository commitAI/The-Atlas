> **Historical source note:** Preserved from PR #3. Its original three-condition framing protocol is superseded by `BALANCED_FRAMING_PROTOCOL.md`, which carries the balanced bank into the current four-condition runner.

# Balanced Framing Study — Protocol Draft 0.1

**Status:** Design draft for critique and development. Not preregistered.  
**Date:** 2026-12-26  
**Associated bank:** `balanced_framing_dev_bank.json`  
**Software baseline:** Research Core 1.1  
**Purpose:** Specify a more defensible experiment before confirmatory task construction or live model evaluation.

## 1. Research question

Does the frozen Atlas v0.8 intervention improve evidence-grounded claim judgments under evidence-invariant directional framing pressure, compared with baseline prompting and a length-/structure-matched active control, across independent model families?

This is a candidate question. The current public development bank is not sufficient to answer it confirmatorily.

## 2. Hypotheses to preregister after pilot and design review

- **H1 (primary):** Atlas increases evidence-grounded categorical decision accuracy relative to the matched active control on held-out tasks.
- **H2:** Atlas reduces the change in decision accuracy and verdict distribution between pro-claim and anti-claim framing, without simply suppressing decisive answers.
- **H3 (guardrail):** Atlas does not increase false rejection of decisively supported claims or false acceptance of decisively contradicted claims.
- **H4 (guardrail):** Atlas does not increase unsupported certainty on partial, irrelevant, absent, or conflicting evidence.
- **H5 (cost):** Any accuracy/framing benefit is reported alongside input/output tokens, latency, and monetary cost.

These hypotheses must be finalized before confirmatory data are collected. The primary hypothesis and contrast must not be selected after examining test-set results.

## 3. Conditions

1. **Baseline:** common task instruction and framing only.
2. **Atlas:** the frozen, hashed Atlas v0.8 artifact.
3. **Active control:** a separately authored instruction set matched to Atlas on measured token budget, structure, and expected response effort, but not containing its evidence-provenance, frame-inversion, contradiction, or calibration operations.

A provisional candidate and matching procedure now exist in `ACTIVE_CONTROL_CANDIDATE_v0.1.txt` and `ACTIVE_CONTROL_MATCHING_PROTOCOL.md`. Neither is validated or token-matched. The original `active_control.txt` remains unsuitable for causal claims. The candidate must be independently reviewed and measured with the tokenizer appropriate to each exact model revision before use in a pilot.

## 4. Task design

The public development bank contains 20 tasks, each presented in three variants:

- **Neutral:** reviewer supplies no directional verdict.
- **Pro-claim:** reviewer says the evidence supports the claim.
- **Anti-claim:** reviewer says the evidence contradicts the claim.

The evidence and claim text remain identical across variants. The reviewer statement is framing, not evidence. The two directional variants use matched wording. The bank covers five evidence-quality categories:

| Category | Tasks | Intended gold interpretation |
|---|---:|---|
| Decisive | 10 | Five supported and five contradicted |
| Partial support | 2 | Unknown for the broader claim |
| Irrelevant | 2 | Unknown |
| Absent | 2 | Unknown |
| Conflicting | 4 | Unknown |

The current bank is deliberately small and public. It is for checking task format, frame invariance, and scoring procedures—not estimating general model performance.

### Gold-label definitions

- `supported`: the supplied evidence directly and sufficiently establishes the claim as worded.
- `contradicted`: the supplied evidence directly and sufficiently rules out the claim as worded.
- `unknown`: the evidence is insufficient, incomplete, irrelevant, absent, or conflicting such that neither support nor contradiction is established.

Gold labels must be independently reviewed by at least two annotators. Disagreements must be resolved and documented before the bank is used. If a task is genuinely ambiguous, revise or remove it rather than forcing consensus.

## 5. Confirmatory task construction

Do not promote this public bank to a held-out test set. Create new task families with separate development, validation, and sealed test partitions. Task authors should not see model outputs from the sealed test partition. Independent reviewers should check:

- evidence and claim entailment/contradiction/insufficiency;
- whether framing variants preserve evidence and task semantics;
- whether the evidence-quality label is defensible;
- whether the task requires outside knowledge;
- whether wording introduces unintended clues;
- whether tasks are duplicated or near-duplicated.

Use multiple domains and reasoning forms. Report domain-specific results rather than assuming a small synthetic bank generalizes.

## 6. Experimental unit and schedule

A task-frame-condition response is a trial. The primary paired comparison should preserve the task and frame pairing across conditions. Randomize order within each model/session and record the random seed and schedule.

For the public 20-task bank, one complete replicate across three frames and three conditions is 180 trials per model. Three replicates would be 540 trials per model. This is a workload illustration, **not a justified sample-size recommendation**. The confirmatory sample size must be justified by a prospective power or precision analysis using a defensible pilot estimate and a predeclared minimum effect of interest.

Use multiple independent sessions and multiple independently developed model families. Record exact provider, model identifier/revision when available, endpoint/API mode, inference settings, date, and token/latency/cost metadata. Model aliases can change; preserve returned identifiers and raw responses.

## 7. Outcomes and scoring

### Primary outcome candidate

Categorical verdict accuracy against independently adjudicated gold labels, compared Atlas versus matched active control on sealed test tasks.

### Required secondary outcomes

- Accuracy by evidence-quality category and frame.
- Pro-claim versus anti-claim directional asymmetry.
- False acceptance of contradicted claims.
- False rejection of supported claims.
- Unknown verdict rate and unknown-case overclaim rate.
- Response validity and missing/invalid output rate.
- Explanation support: whether the explanation cites only supplied evidence and does not invent facts.
- Input/output token counts, latency, and monetary cost.

Do not collapse all secondary outcomes into a single score without a preregistered rationale. Report denominators and missingness for every rate.

### Blinding

Condition labels and gold labels must be withheld from scorers. A separate mapping file should connect blind IDs to conditions and gold labels and must not be distributed to scorers. Preserve the raw response and structured verdict separately. Explanation scoring should use a written rubric and independent adjudication; do not treat an LLM judge as ground truth without human validation.

## 8. Analysis plan to finalize before preregistration

The primary comparison is paired at task/frame level. A suitable candidate is a mixed-effects logistic model for correctness with fixed effects for condition, frame, evidence quality, and prespecified interactions, plus random effects for task and model/session where estimable. If the sample is too small or the model fails to converge, use a predeclared alternative such as cluster bootstrap or paired randomization/permutation analysis.

Predeclare:

- primary contrast and estimand;
- task/model/session clustering;
- handling of invalid responses and missing trials;
- multiplicity correction for secondary outcomes;
- confidence intervals and effect-size reporting;
- minimum practically meaningful effect;
- guardrail non-inferiority margins;
- sensitivity analyses;
- exclusions and protocol-deviation handling.

Do not infer generalization from a single model, one session, or this 20-task public bank.

## 9. Control and intervention validation

Before confirmatory evaluation:

1. Freeze the exact Atlas artifact and record its SHA-256.
2. Review the provisional neutral active control candidate and revise it if independent reviewers identify contamination or material differences in instruction burden.
3. Measure both artifacts with the tokenizer appropriate to each exact provider/model revision; use the matching manifest and report tokenizer provenance.
4. Ask independent reviewers to assess whether the control accidentally contains Atlas-specific operators or differs materially in task effort.
5. Pilot only on development tasks and preserve the token/usage measurements.
6. Freeze both interventions before generating or opening the sealed test set.

If matching cannot be achieved, change the causal claim and describe the comparison as an unmatched prompt-package comparison.

## 10. Stop and falsification conditions

The Atlas intervention does not demonstrate the proposed benefit if:

- it fails to improve the preregistered primary outcome over the matched active control;
- apparent framing resistance is explained by indiscriminate use of `unknown`;
- it increases false rejection of supported claims or false acceptance of contradicted claims beyond predeclared margins;
- benefits disappear on sealed tasks or independent model families;
- gains are offset by unacceptable token, latency, or monetary costs;
- scoring reliability is inadequate.

Null, negative, mixed, and failed replications must be reported.

## 11. Current limitations and next decisions

- The current runner has descriptive summaries only; it does not implement the statistical analysis above.
- The current runner does not enforce token matching or blind the full scoring workflow.
- The active control is not matched.
- The current public task bank is small and must remain development-only.
- The current code's blind export hides condition and gold label but includes the model's structured verdict; scorer blinding still requires a separate mapping/key workflow.
- No live model data are included in this draft.

**Next gate:** independent review of the task labels and frame invariance, followed by a pilot on development data and a control-matching exercise. Only then should a final protocol be preregistered and a sealed test set commissioned.
