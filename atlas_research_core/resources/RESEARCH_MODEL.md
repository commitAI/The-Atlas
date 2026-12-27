# The Atlas research model

**Status:** Proposed operating model for Atlas 2.0.

## 1. From isolated experiments to cumulative research

Atlas organizes research around linked records:

1. **Question:** an uncertainty worth resolving.
2. **Hypothesis:** a falsifiable proposed answer.
3. **Protocol:** a frozen plan for testing it.
4. **Artifact:** the exact intervention, model, code, dataset, evaluator, or configuration.
5. **Execution:** what was actually run, with environment, budget, and deviations.
6. **Observation:** raw outputs, measurements, failures, and events.
7. **Analysis:** transformations, scoring, statistics, and interpretation.
8. **Critique:** independent review, alternative explanations, and objections.
9. **Replication:** a new execution by an independent operator or system.
10. **Synthesis:** a bounded statement of what the total evidence supports and what remains unresolved.

Not every question requires every record type, but omissions must be visible rather than silently assumed.

## 2. Separate the layers of knowledge

| Layer | Meaning | Example |
|---|---|---|
| Source | Where information came from | paper, API response, benchmark, annotation |
| Observation | What was directly recorded | model returned a JSON verdict |
| Measurement | Defined transformation of observations | exact-match accuracy on a specified set |
| Interpretation | What the measurement may mean | intervention may reduce framing sensitivity |
| Hypothesis | Proposed explanation or prediction | provenance tracking improves performance |
| Conclusion | What the full evidence justifies | effect replicated on two held-out task families |
| Recommendation | Proposed action | run a larger confirmatory study |

A source can be authentic while its claim is false. An observation can be accurate while its interpretation is mistaken. A metric can be computed correctly while failing to measure the intended construct.

## 3. Claim lifecycle

Suggested non-automatic statuses:
- proposed
- under_test
- supported_in_one_study
- replicated
- supported_with_scope_limits
- mixed_evidence
- challenged
- not_supported
- retracted
- superseded

These labels are descriptors, not universal truth probabilities. A claim must not become replicated solely because the same operator reran the same code on the same data. Replication independence must be described.

## 4. Hypothesis quality

A useful hypothesis identifies the intervention, outcome and operational definition, target systems and task domain, comparator, expected direction, guardrails and possible regressions, resource budget, falsification condition, and plausible alternative explanations.

Exploratory hypotheses are welcome. Label them exploratory; do not present them as preregistered confirmatory findings.

## 5. Evaluating improvements to AI

When Atlas studies a proposed improvement, distinguish:
1. **Target outcome:** Did the modified system improve on the intended task or capability?
2. **Generalization:** Did the improvement transfer beyond examples, tasks, or evaluators used to create it?
3. **Improver quality:** If an AI proposed the change, did the system doing the improving become better at producing useful changes?
4. **Net value:** Were benefits retained under matched resource budgets and acceptable safety, reliability, and regression constraints?

An increase on the optimization evaluator alone answers none of these conclusively.

As applicable, use frozen baselines and artifact hashes; matched compute, token, time, and tool budgets; separate development, validation, and sealed test sets; independent evaluators; full-loop repetitions; out-of-distribution tasks; regression and safety suites; cost and failure accounting; and independent human adjudication.

Do not combine these dimensions into an opaque overall score unless the weighting is justified and each dimension is also reported.

## 6. Evidence graph

Records should reference one another by stable identifiers and content hashes. Relationships may include supports, contradicts, replicates, fails_to_replicate, extends, depends_on, uses_artifact, uses_dataset, evaluates, supersedes, and revises.

The graph should trace a conclusion backward to observations and forward to later replications or critiques.

Hashes provide integrity checks against accidental changes. They do not prove that an observation is true, that an author is honest, or that a record has not been replaced elsewhere. Signatures, trusted timestamps, and access controls are separate concerns.

## 7. Cumulative synthesis

A synthesis is not a summary of the most persuasive paper. It compares the available evidence and states the question and scope, included and excluded studies, differences in models and protocols, direct versus conceptual replications, effect estimates and uncertainty, contradictory and null results, likely biases, unresolved confounders, and the next experiment most likely to reduce uncertainty.

A future AI system should be able to challenge the synthesis by pointing to specific records and explaining the disagreement.

## 8. Knowledge for future AI systems

Prefer stable IDs, versioned schemas, explicit timestamps, content hashes, machine-readable metadata with human-readable explanations, controlled vocabularies with extension points, source links and licenses, safe raw-data preservation, explicit missingness, and migration paths.

Do not imply that reading an Atlas record updates a model's weights or preserves knowledge beyond its actual context or memory mechanisms. Here, learning from Atlas means retrieving, reasoning over, testing, and reusing recorded evidence within the capabilities and permissions of a runtime.

## 9. No privileged method

Atlas itself is a candidate methodology. It may be wrong, incomplete, or less useful than a simpler alternative. Methods compete on the quality of evidence they produce, not on whether they conform to Atlas vocabulary.
