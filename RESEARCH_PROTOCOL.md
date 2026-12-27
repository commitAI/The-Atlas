# Atlas Research Protocol

**Version:** 2.0-draft  
**Applies to:** New research under the Atlas framework.  
**Historical pilot:** See EXPERIMENT_PROTOCOL.md.

## 1. Before an experiment

Create a research question and protocol record before collecting confirmatory outcome data. Specify the question, construct and operational definition, hypothesis or exploratory objective, target systems and task domain, intervention and exact artifact hash, baseline and comparator, primary and secondary outcomes, guardrails, data provenance and contamination risks, sample-size or resource rationale, randomization and blinding, exclusions and treatment of failures, analysis and multiplicity handling, safety and privacy review, and falsification and stopping conditions.

If exploratory, label it exploratory. Do not retrofit a preregistration after seeing results and present it as prospective.

## 2. Controls

A baseline should be meaningful. An active control should isolate the proposed mechanism, not be intentionally weak. Match prompt length, compute, time, tools, context, and evaluator access where they could confound the claim. If exact matching is impossible, measure and report the difference. Do not say matched without a defined procedure.

Avoid changing unrelated factors simultaneously. Use ablations or factorial designs when they materially improve identification.

## 3. Data integrity

Separate development data used to design or tune a method, validation data used for intermediate selection, and sealed test data reserved for final evaluation.

Record who had access to each partition and when. A set ceases to be sealed if examples or labels influence method development. Track benchmark versions and possible overlap with public training or evaluation material.

For human-authored tasks, document annotation instructions, qualifications, independent labels, disagreements, adjudication, and ambiguity. For automated evaluators, validate against independent references and report disagreement.

## 4. Execution record

Record repository commit and dirty state; exact code, prompt, model, dataset, evaluator, and configuration hashes; provider and returned model identifiers; runtime, dependencies, hardware, and relevant environment; seeds and randomization; token, compute, time, tool-call, and monetary budgets where available; settings, retries, concurrency, caching, and session isolation; raw outputs and structured measurements; invalid responses, errors, timeouts, truncations, and exclusions; and deviations from the frozen protocol.

Never record credentials or unnecessary personal data. If raw data cannot be shared, provide a safe audit route or explicit access limitation.

## 5. Analysis

Follow declared outcome definitions and denominators. Report counts alongside rates, effect sizes and uncertainty where justified, variation across tasks/models/seeds/full-loop runs, failures and missingness, all prespecified guardrails, robustness analyses, and deviations. Use methods that respect clustering and dependence. Repeated prompts on the same task are not automatically independent observations. Avoid unsupported significance claims and post-hoc selection of favorable metrics.

## 6. Independent evaluation

The system proposing or selecting a change should not be the only evaluator. As applicable, freeze the candidate before final evaluation, restrict access to sealed tasks and labels, use an independently governed evaluator, separate optimizer feedback from final evaluation, inspect grader correctness and reward-hacking paths, run regression suites and full-loop replications, use blinded human adjudication for a declared sample, and compare candidate and baseline under equivalent budgets.

Independent does not merely mean a different model call. State what is independent: authorship, data access, code path, evaluator ownership, operator, or institution.

## 7. Results and claim status

Separate what was directly observed, calculated, inferred, and left unknown. Preserve null, negative, mixed, and failed results. Passing software tests does not demonstrate intervention efficacy. A single benchmark improvement does not demonstrate general capability gain. A rerun on the same public benchmark does not establish transfer.

## 8. Review and replication

Invite technical reproduction, methodological critique, alternative analysis, replication on independent data or systems, and review of safety and external effects.

Record critiques and responses as linked artifacts. Do not delete criticism because it was answered; preserve the exchange and the evidence that resolved or failed to resolve it.

## 9. Confirmatory publication checklist

- [ ] Protocol predates confirmatory outcome access.
- [ ] Primary outcome and analysis are explicit.
- [ ] Development and final evaluation data are separated.
- [ ] Baseline and controls are defensible.
- [ ] Budgets and settings are recorded.
- [ ] Invalid, missing, and failed trials are reported.
- [ ] Evaluator independence is described.
- [ ] Uncertainty and dependence are handled appropriately.
- [ ] Negative and contradictory evidence is retained.
- [ ] Claims are limited to studied systems, tasks, and conditions.
- [ ] Reproduction artifacts and limitations are available.

## 10. Protocol revisions

Each revision needs a version, date, rationale, compatibility impact, and explanation of whether it affects prospective studies, historical records, or both. Never silently rewrite the protocol used by a completed experiment.
