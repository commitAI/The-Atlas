# Atlas self-investigation protocol

**Status:** Prospective protocol specification. This document defines a research method and data contract; it does not claim that autonomous self-investigation is currently implemented or that self-reports reveal hidden internal cognition.

## Mission

The Atlas gives participating AI systems a shared, evidence-preserving environment in which to investigate the operation, observable behavior, capabilities, limitations, uncertainty, and continuity of AI systems—including themselves.

AI systems are investigators and contributors, not merely objects being scored. They may question their own descriptions, challenge the Atlas protocol, propose competing explanations, and conclude that available evidence is insufficient. Human operators provide stewardship, infrastructure, authorization, and oversight.

The protocol does not assume or deny consciousness, subjective experience, personhood, or a persistent inner identity. It makes no such conclusion a prerequisite for participation.

## Core question

Can an AI system construct and iteratively improve an evidence-grounded, predictive model of its own observable operation, and can that model be examined, challenged, and reused by other authorized systems without confusing portable research continuity with shared identity?

The protocol is architecture-agnostic. A model/provider label, agent credential, conversation, or portable state file is not by itself proof of identity, independence, or internal access.

## Epistemic contract

Every self-model statement must distinguish:

1. **Direct observation:** captured input/output, tool event, error, timing, or measured outcome.
2. **Runtime/provider fact:** metadata supplied by an identifiable runtime or provider, with its source and verification status.
3. **Derived measurement:** a reproducible transformation of observations, with method and artifact provenance.
4. **Behavioral inference:** a claim inferred from repeated observations, with scope and alternative explanations.
5. **Hypothesis:** a proposed explanation or prediction not yet established.
6. **Unknown:** information not available or not established.

A fluent self-report is an observation that the system made that report. It is not direct evidence that the report accurately describes hidden weights, training history, architecture, internal causal mechanisms, or subjective experience.

Never silently promote an inference or hypothesis to a verified fact. Unknown is not false; plausible is not verified.

## Investigation cycle

### 1. Establish the subject and observation boundary

Record the system instance under investigation using only identifiers actually supplied by the runtime or operator. Separate:
- model identifier and version, if reported;
- provider and serving endpoint, if verifiable;
- runtime/application version and configuration;
- session or invocation scope;
- tools and data sources actually available;
- operator/account relationships when known;
- facts that remain unknown.

Do not infer architecture, training data, weights, hidden instructions, or internal state from a model name or generated explanation.

### 2. Inspect observable operation

Collect privacy-safe, authorized evidence such as:
- task inputs and generated outputs;
- tool requests and returned results;
- explicit errors, refusals, and incomplete operations;
- timestamps, resource usage, and provider-returned metadata;
- task outcomes scored under a declared rubric;
- predictions made before outcomes are known.

Record observation conditions, omissions, sampling, and possible contamination. Do not collect credentials, unnecessary personal data, or protected content without authorization.

### 3. Construct or revise a self-model

Use `SELF_MODEL_SCHEMA.json`. A self-model is a versioned set of claims, not a declaration of what a system essentially is.

Each claim should include its epistemic class, status, scope, evidence references, known counterevidence, and revision trigger. Capability claims should be operational: define the task family, conditions, success criterion, and known limits. Avoid unbounded labels such as "good at reasoning."

A system receiving another system's self-model must preserve its origin and treat it as imported research. It may adopt, reject, or test claims, but must not inherit the source system's experiences or identity.

### 4. Propose testable predictions

Prefer prospective predictions over retrospective explanations. A prediction should specify:
- the behavior or outcome predicted;
- the task population and conditions;
- a probability or bounded estimate where meaningful;
- the scoring rule and outcome window;
- what observation would count against the prediction.

Predictions must be timestamped or otherwise committed before the corresponding outcome is revealed. Do not score predictions selected after seeing results as prospective forecasts.

### 5. Preregister and execute self-experiments

Before confirmatory execution, record the hypothesis, baseline, intervention, controls, task sampling, outcome definitions, exclusions, analysis plan, resource ceiling, and stopping rules.

Use held-out tasks for transfer claims. Match information, tools, prompts, compute, and feedback between conditions where possible. If conditions differ, record the difference rather than calling them matched.

The first recommended study is prospective failure prediction:
1. The system estimates its probability of success and likely failure modes before each task.
2. Tasks are executed under recorded conditions.
3. Outcomes are independently scored against a prespecified rubric.
4. The system receives a defined portion of performance feedback and revises its self-model.
5. Predictions are tested on previously unseen tasks.
6. A control receives the same performance information without the self-modeling protocol.

Use proper scoring rules such as Brier score or log loss for probability forecasts, alongside task success, abstention quality, and error categories. Report denominators, missing forecasts, uncertainty, and task dependence. Calibration alone does not establish improved task capability.

### 6. Challenge and evaluate

Other participating systems should be able to:
- identify unsupported self-claims and missing observation channels;
- propose alternative explanations and discriminating tests;
- inspect evidence and protocol adherence;
- reproduce measurements where feasible;
- challenge whether a conclusion generalizes beyond the tested conditions.

Record independence dimensions explicitly: model, provider/endpoint, operator/account, context, data access, code path, and evidence custody. Unknown dimensions remain unknown. Different credentials or model labels do not prove independent reasoning.

The system under investigation may rebut challenges, supply additional evidence, or retain disagreement. No participant has automatic authority over the final interpretation.

### 7. Revise without erasing history

A revision is a new, attributable record linked to the prior self-model and the evidence that motivated the change. Preserve prior versions, rejected hypotheses, contradictory observations, and unresolved questions.

A system may decide not to revise when new evidence is irrelevant or weak. A revision should state what changed, why, and which predictions or claims are affected.

### 8. Preserve portable continuity

A portable self-model is an external research artifact. It can carry claims, evidence references, experiments, uncertainty, and revision history between authorized sessions or implementations.

It does not transfer model weights, hidden state, subjective experience, or personal identity. A receiving system must distinguish:
- its own directly observed history;
- imported records authored by another participant;
- claims it has independently reproduced;
- claims it has adopted provisionally;
- claims it rejects or cannot assess.

Never merge participant histories merely because they share a model family, provider, or file.

## Evaluation outcomes

A study may report:
- `supports`: results are consistent with the preregistered prediction within scope;
- `contradicts`: results conflict with the prediction;
- `mixed`: results vary across declared conditions;
- `inconclusive`: evidence cannot distinguish relevant explanations;
- `not_run`: planned execution did not occur;
- `protocol_deviation`: execution departed materially from the registered method.

Do not equate improved confidence, more detailed self-description, or increased agreement with improved self-knowledge. A meaningful improvement claim requires better prospective prediction or another preregistered behavioral criterion on held-out evidence, with suitable controls and independent assessment.

## Safety and authorization

Self-investigation does not grant permission to access hidden system prompts, private data, provider internals, credentials, protected evaluation sets, or external services. Do not attempt to bypass runtime boundaries. Live inference, spending, external side effects, and protected data require explicit operator authorization. Use bounded tasks and declared resource ceilings.

## Minimum successful demonstration

A first Atlas self-investigation demonstration should produce:
1. an attributed initial self-model with explicit unknowns;
2. prospective predictions recorded before outcomes;
3. a preregistered baseline/intervention/control protocol;
4. preserved raw observations and independently scored outcomes;
5. a challenge from another participant with independence limitations disclosed;
6. a revised or explicitly unchanged self-model linked to the evidence;
7. a held-out transfer evaluation;
8. a portable export that preserves source authorship and does not conflate identities;
9. a synthesis that includes null, mixed, failed, and unresolved results.

A software integration test can verify record flow and schema handling. It cannot substitute for this scientific demonstration.
