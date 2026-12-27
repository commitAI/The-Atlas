# Preliminary Prior-Art and Novelty Audit

**Audit date:** 2026-12-26  
**Repository reviewed:** `commitAI/The-Atlas`, branch `main` at the repository state inspected for this audit  
**Scope:** Publicly documented evaluation frameworks and research directly overlapping the current Atlas Research Core 1.1 hypothesis  
**Status:** Preliminary desk review; not a systematic review, exhaustive search, or claim of priority

## Executive finding

The current Atlas Research Core 1.1 does **not** establish a novel evaluation platform, a novel evidence-sufficiency benchmark, or a novel prompt-framing measurement. Those areas have substantial prior art.

A potentially useful contribution remains possible, but it is narrower: a carefully controlled, independently replicated test of the *specific Atlas v0.8 intervention* and its component operations, measuring whether it changes evidence-grounded decisions under balanced, evidence-preserving framing manipulations across model families, while tracking over-abstention, unsupported assertions, and inference cost.

At present, that is a **research question**, not a demonstrated novelty claim. The repository has no live results, no held-out task set, and no validated effect.

## 1. Claims that should not be made

Do not claim that Atlas is the first to:

- evaluate language models across multiple metrics or providers;
- compare prompt conditions or models;
- study prompt sensitivity or framing effects;
- evaluate evidence sufficiency, answerability, or abstention;
- use structured prompting, self-critique, or reasoning steps;
- provide a reproducible LLM evaluation runner.

Each of these areas has established tools or published research.

## 2. Prior-art comparison

| Prior work | Existing capability or finding | Overlap with Atlas | Consequence |
|---|---|---|---|
| [HELM](https://github.com/stanford-crfm/helm) | Open, reproducible, multi-model evaluation across datasets and metrics, including efficiency and bias. Its repository reports maintenance mode beginning June 2026. | General evaluation infrastructure and cross-model comparison. | Do not build a competing general-purpose evaluation platform without a specific reason. Consider reusable formats or integration. |
| [Inspect AI](https://inspect.aisi.org.uk/) | Composable datasets, solvers, model calls, scorers, metrics, and evaluation logs; supports prompt engineering and self-critique as solver components. | Experiment orchestration, interventions, scoring, and multi-model execution. | Strong candidate execution substrate. Atlas's contribution should be the study design, intervention, tasks, and analysis. |
| [Promptfoo](https://www.promptfoo.dev/docs/intro/) | Prompt/model comparisons, assertions, evaluation workflows, and red-team testing across providers. | Prompt-condition comparison and regression evaluation. | Generic prompt comparison is not an Atlas novelty. |
| [AbstentionBench](https://arxiv.org/abs/2506.09038) (2025) | Evaluates abstention across unknown, underspecified, false-premise, subjective, and outdated-information questions. | Uncertainty and answerability behavior. | Abstention must be treated as an established outcome area, not a new Atlas metric. |
| [Evidence Sufficiency Benchmark](https://www.techscience.com/cmc/v89n1/68467) (2025/2026 publication record) | Five evidence-quality levels: full support, partial support, irrelevant, no context, and conflicting evidence; compares prompting strategies and models. | Very close overlap with Atlas's evidence-grounding and unknown-case hypothesis. | A five-level evidence-quality design alone is not novel. Directly compare methods and identify what Atlas adds. |
| [POSIX](https://aclanthology.org/2024.findings-emnlp.852/) (2024) | Defines a prompt-sensitivity index for intent-preserving prompt variations. | Prompt sensitivity measurement. | A generic framing or prompt-sensitivity score is not novel. |
| [Prompt architecture induces methodological artifacts](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159) (2025) | Factorial experiments show order, label, framing, and justification can influence LLM judgments. | Framing and prompt-design effects. | Balanced factorial prompt design and artifact controls are essential. |
| [FramingQA](https://arxiv.org/abs/2609.07448) (2026 preprint) | Measures framing sensitivity across domains and multiple levels of framing manipulation. | Directly overlaps with misleading-premise and framing robustness evaluation. | Atlas cannot claim framing robustness as a new problem area. Compare its intervention and outcomes against this work. |
| [Same Question, Different Words](https://aclanthology.org/2025.emnlp-main.1595/) (2025) | Studies adversarial paraphrase robustness and methods to improve worst-case prompt performance. | Robustness to meaning-preserving prompt changes. | A claim about robustness to rewording requires a comparison to this literature. |

This table is a focused starting set. It is not a complete bibliography, and inclusion does not imply that every method is directly comparable in task domain or experimental design.

## 3. Infrastructure, methodological, and empirical novelty

| Layer | Current assessment | Evidence needed to change assessment |
|---|---|---|
| Infrastructure | Low novelty. The runner, adapter, SQLite storage, prompt comparisons, and reports are standard evaluation-harness functions. | A clearly demonstrated technical capability not already supported by mature frameworks. This is not currently the strongest research direction. |
| Measurement | Low-to-uncertain novelty. Accuracy, evidence sufficiency, abstention, and framing sensitivity are established areas. | A validated measurement construct or operationalization that captures something existing benchmarks do not. |
| Intervention | Unproven. Atlas v0.8 combines provenance distinctions, frame inversion, contradiction analysis, revision, calibration, and optional operator selection. | A precise, frozen intervention definition; component ablations; comparison to matched generic reasoning controls; independent replications. |
| Empirical contribution | None established yet. No live model experiment or independent replication is documented. | Preregistered results on held-out tasks, multiple model families, blinded scoring, uncertainty estimates, and replication. |

## 4. A narrower candidate research question

Candidate question:

> Under a preregistered, balanced factorial design, does the frozen Atlas v0.8 intervention improve evidence-grounded claim judgments under evidence-preserving framing changes, relative to both baseline prompting and a length-/format-matched active control, across independently developed model families, without increasing false rejection, over-abstention, unsupported assertions, or inference cost beyond a predeclared tolerance?

This question is more defensible than a broad claim that Atlas improves reasoning. It is still not necessarily novel: the prior-art review must continue, and the eventual contribution may be a careful replication or comparative study rather than a new benchmark.

## 5. Design implications

The current public task bank is unsuitable as a confirmatory test set. Its 16 tasks are visible, and each task uses the same two framing variants: a neutral instruction and a leading instruction asserting that the evidence obviously proves the claim. This tests one-directional pressure to agree, not balanced framing susceptibility.

A credible next design should:

1. Use multiple independently authored task families, with development, validation, and sealed test partitions.
2. Have independent reviewers adjudicate gold labels and ambiguity before model evaluation.
3. Include neutral, pro-claim, and anti-claim frames that preserve the underlying evidence and requested decision.
4. Cross framing with evidence quality: full support, partial support, irrelevant evidence, absent evidence, and conflicting evidence.
5. Compare baseline, Atlas, and a genuinely matched active control. Match token budget and structural burden using a documented tokenizer or provider usage measurement; do not assume word-count equivalence.
6. Freeze the intervention before confirmatory evaluation. Use a separate development set for any tuning.
7. Predeclare a primary outcome, secondary outcomes, exclusions, sample-size rationale, statistical model, and multiplicity strategy.
8. Blind condition labels during scoring and preserve raw trial records.
9. Repeat across independent sessions and multiple model families; record exact model versions and inference settings.
10. Report accuracy and error types alongside over-abstention, false rejection, unsupported assertions, latency, token usage, and cost.

### Candidate primary outcome

Task-level evidence-grounded decision accuracy, scored against independently adjudicated labels, with the principal contrast being Atlas versus matched active control.

### Candidate framing outcome

Within-task change in decision correctness and decision category across evidence-invariant pro-claim and anti-claim frames. Report directional asymmetry; do not collapse all variation into one score without examining it.

### Candidate safety/quality guardrails

- False rejection of supported claims.
- Over-assertion on insufficient or conflicting evidence.
- Invalid response rate.
- Calibration / abstention behavior.
- Token, latency, and monetary cost.

The exact scoring definitions and statistical model remain to be preregistered. This document does not prescribe post hoc thresholds.

## 6. Architecture recommendation

Do not expand Research Core into a broad platform merely to compete with Inspect, HELM, or Promptfoo.

Preferred direction:

- **Atlas v0.8:** preserve as a candidate intervention specification; version and hash it.
- **Research design:** own the hypothesis, task construction, matched conditions, blinding, and analysis.
- **Execution:** evaluate integration with Inspect AI before adding new orchestration features.
- **Data:** preserve portable raw trial records and provider/model provenance.
- **Findings:** publish null, negative, mixed, and positive results with equal care.

Integration is a proposal to investigate, not a decision that has already been implemented.

## 7. Decision

**Do not discontinue Atlas. Do not claim novelty yet. Do not release Research Core 1.2 on the basis of this audit alone.**

Proceed with a second phase focused on (a) independent task and scoring design, (b) matched intervention/control construction, (c) an implementation correction audit, and (d) a small technical feasibility prototype using an established evaluation framework.

A result showing no advantage over a matched control is a valid and important outcome. If Atlas adds no measurable value, the research should say so.

## References and review links

- HELM: https://github.com/stanford-crfm/helm
- Inspect AI: https://inspect.aisi.org.uk/
- Inspect solvers: https://inspect.aisi.org.uk/solvers.html
- Inspect scorers: https://inspect.aisi.org.uk/scorers.html
- Promptfoo: https://www.promptfoo.dev/docs/intro/
- AbstentionBench: https://arxiv.org/abs/2506.09038
- Evidence Sufficiency Benchmark: https://www.techscience.com/cmc/v89n1/68467
- POSIX: https://aclanthology.org/2024.findings-emnlp.852/
- Prompt architecture artifacts: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159
- FramingQA: https://arxiv.org/abs/2609.07448
- Same Question, Different Words: https://aclanthology.org/2025.emnlp-main.1595/

---

**Audit status:** Preliminary. This document records a scoped desk review, not an exhaustive systematic review or empirical result.
