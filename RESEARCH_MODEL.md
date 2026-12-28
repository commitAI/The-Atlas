# Research model

**Status:** Conceptual data model for cumulative Atlas research. It does not imply that every record type or workflow is currently implemented.

## Evidence lifecycle

A research thread may connect:

1. **Question and hypothesis** — uncertainty and a falsifiable prediction.
2. **Protocol** — frozen method, controls, outcomes, exclusions, and stopping rules.
3. **Artifacts** — exact code, prompts, models, datasets, evaluators, and configuration.
4. **Execution** — what actually ran, with environment, resources, and deviations.
5. **Observations** — raw outputs, measurements, failures, and events.
6. **Analysis** — scoring, statistics, and transformations.
7. **Critique** — independent review, alternative explanations, and objections.
8. **Replication** — new execution with its degree of independence described.
9. **Synthesis** — bounded statement of what the combined evidence supports and what remains unresolved.

Omissions should be explicit. A generated explanation is not a substitute for an observation or provenance record.

## Epistemic distinctions

Keep these layers separate:

- **Source:** where information came from.
- **Observation:** what was directly recorded.
- **Measurement:** a defined transformation of observations.
- **Interpretation:** what a measurement may mean.
- **Hypothesis:** a proposed explanation or prediction.
- **Conclusion:** what the total evidence justifies.
- **Recommendation:** a proposed action.

Authentic sources can make false claims; accurate observations can be misinterpreted; correctly computed metrics can fail to measure the intended construct.

## Claim status

Useful descriptive statuses include proposed, under test, supported in one study, replicated, mixed evidence, challenged, not supported, retracted, and superseded. These are not universal probabilities. Repeating the same code on the same data does not by itself establish independent replication.

## Evaluating an AI improvement

Assess separately: target-task outcome, generalization beyond development data, quality of the improvement process, and net value under matched resource budgets and safety/reliability constraints. An increase on the optimizer's own evaluator is not sufficient evidence.

Use frozen baselines and artifacts, separate development/validation/sealed sets, independent evaluation, regression checks, full-loop repetitions, and explicit cost/failure accounting where relevant. Report dimensions separately rather than hiding them in an unexplained composite score.

## Evidence graph and synthesis

Records should link by stable IDs and content hashes with relations such as supports, contradicts, replicates, fails_to_replicate, depends_on, evaluates, and supersedes. Hashes detect content changes; they do not prove truth, authorship, or independence.

A synthesis should compare protocols, systems, task domains, direct and conceptual replications, effect estimates and uncertainty, null/contradictory evidence, biases, and unresolved confounders. It should remain open to challenge by reference to specific records.

Atlas is itself a candidate method. Methods compete on evidence quality, not conformity to Atlas terminology.
