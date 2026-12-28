# Open-model and agent-framework evaluation protocol

**Version:** 0.1-draft  
**Status:** design proposal; not registered, implemented, or run  
**Budget policy:** no standing dollar ceiling is set by this protocol; resources and costs are disclosed per run  
**Execution strategy:** local-first, hosted inference only where needed

## 1. Research question

Under controlled tasks and declared resource limits, what capabilities and failure modes are observed in selected open-weight language models, and what additional effects—positive, negative, or neutral—are associated with using selected agent frameworks rather than calling the same models directly?

This protocol does not assume that agent frameworks improve models, that open-weight models are equivalent to closed APIs, or that a framework is useful merely because it can complete a demonstration.

## 2. Two distinct experimental tracks

### Track A — model behavior

Evaluate exact model artifacts or served model identifiers directly, without an agent framework. Each observation identifies the model release/checkpoint, quantization, inference runtime, hardware or hosted endpoint, serving configuration, tokenizer/chat template where available, sampling settings, context limit, and resource use.

### Track B — framework effects

Evaluate framework configurations as systems. A framework observation must identify framework name/version, exact model and serving route, agent prompt/configuration hash, tools and permissions, memory/state policy, max steps, timeout, token and monetary limits, runtime environment, and all relevant traces.

Where feasible, compare a framework condition with a direct-model baseline using the same underlying model, task, information, and comparable resource limits. Report unavoidable mismatches rather than calling them equivalent.

Model-only and framework-level outcomes must not be pooled into a single leaderboard.

## 3. Inventory and eligibility

The accompanying `OPEN_SYSTEM_INVENTORY_0.1.json` is a discovery seed, not a claim of exhaustive coverage or a statement that every listed system is currently downloadable, runnable, or licensed for every use.

An inventory entry becomes eligible for a run only after an operator verifies:
- exact release/checkpoint or framework version and immutable identifier;
- source and retrieval date;
- license and access terms;
- supported runtime and hardware requirements;
- inference route and any provider pricing;
- safety and tool-permission profile;
- known evaluation or benchmark contamination risks.

Record unavailable, incompatible, unlicensed, or resource-infeasible entries with reasons. Never silently drop them. Refresh the discovery inventory on a declared schedule; freeze a dated snapshot for each experiment.

“Open-weight” describes availability of weights, not necessarily open training data, training code, or unrestricted licensing. Classify these separately.

## 4. Initial study design

Use a staged design to avoid consuming resources on a huge, uninterpretable Cartesian product.

**Stage 0 — inventory and environment validation**
- Create a dated candidate inventory with exact versions.
- Validate local runtime on at least one small model.
- Validate a hosted inference route only if local execution cannot cover a selected model.
- Validate framework installation and tool isolation with synthetic tasks.
- No capability claims; any external service use must follow its actual access terms and an explicitly recorded authorization.

**Stage 1 — model-only screening**
- Select a stratified, feasible sample across model families and size classes.
- Use a small, public development task set for pipeline debugging only.
- Record all failures, invalid outputs, resource consumption, and exclusions.
- Do not use this stage for confirmatory claims or to select favorable examples for publication.

**Stage 2 — framework comparison**
- Select a limited set of frameworks representing distinct system types: a graph/workflow orchestrator, a multi-agent framework, and a task-executing coding/browser agent.
- Use the same underlying model for direct and framework conditions wherever technically possible.
- Use a balanced incomplete-block design if full model-by-framework coverage is infeasible. Publish the assignment matrix before outcome collection.
- Keep framework-specific tasks and tool affordances explicit; do not compare a coding agent with a plain text model on an ill-defined common score.

**Stage 3 — independent replication**
- Freeze the protocol, tasks, code, and analysis before confirmatory execution.
- Use held-out tasks not exposed during framework configuration.
- Seek independent reproduction by an operator who did not build the tested configuration.

The exact candidate sample, task bank, trial counts, repetitions, and assignment matrix must be committed in a dated preregistration before Stage 1 outcome data are collected. This document intentionally does not pretend those choices have already been frozen.

## 5. Task design

Use a small set of clearly specified task families, such as:
- factual retrieval from supplied documents, with citations to source passages;
- structured transformation and constraint following;
- multi-step reasoning with objectively checkable answers;
- code modification in a sandbox with tests;
- tool selection and execution under least-privilege permissions;
- recovery from tool errors and ambiguous instructions.

Each task needs an explicit success rubric, expected evidence, allowed resources, stop conditions, and failure categories. Separate development tasks from sealed evaluation tasks. Public benchmark overlap and contamination must be documented.

Do not use model-generated grading as the sole ground truth. Prefer deterministic tests and reference answers where possible; use blinded human adjudication for ambiguous cases and report inter-rater disagreement.

## 6. Outcomes

Prespecify a small primary outcome per task family. Candidate secondary measures:
- task success under the declared rubric;
- correctness and completeness;
- unsupported claims and citation validity;
- tool-call precision, necessity, and errors;
- recovery after tool failure;
- constraint and permission violations;
- wall-clock time and number of steps;
- input/output tokens, peak memory, accelerator time, and estimated monetary cost;
- invalid output, timeout, crash, refusal, and missingness rates.

Report counts and denominators, not only percentages. Treat tasks and repeated runs as clustered observations; do not assume each tool call or sample is an independent trial.

## 7. Resource and safety controls

- There is no standing dollar ceiling in this protocol. Each run records its resource plan and any applicable authorization before execution; do not invent a budget or assume spending is authorized.
- Prefer local inference when feasible; report hardware, energy proxies if measured, runtime, and memory. Local compute is not costless and must not be described as free.
- Before using a paid or metered service, verify the applicable terms and current prices, and record exact model IDs, expected usage, token limits, concurrency, timeout, and trial count. Seek research access, grants, free tiers, or explicit provider sponsorship where appropriate, but never presume that scientific use makes a service free.
- Use provider-side spending limits where available. Workflow estimates are not billing hard caps.
- Fail closed when model identity, access terms, or applicable usage charges cannot be verified. If access is explicitly free or sponsored, record the basis and scope of that access.
- No automatic retries that incur hidden charges. A retry is a separately recorded attempt.
- Agent tools run in isolated, disposable sandboxes with least privilege, no access to secrets, no unrestricted host filesystem, and no uncontrolled network access.
- Never expose repository credentials or API keys to agent tasks. Log tool permissions and attempted boundary violations.
- Stop when a run-specific resource limit is reached, on repeated infrastructure failure, unexpected external side effects, or a safety boundary violation.

## 8. Provenance record

Every run must preserve:
- protocol version and hash; repository commit and dirty state;
- inventory snapshot and hash;
- task-set version/hash and task IDs;
- exact model/checkpoint and framework/runtime versions;
- configuration, system/developer/task prompt hashes;
- inference settings, hardware, endpoint class, and environment;
- seed, run ID, timestamps, concurrency, timeout, and retry policy;
- raw request/response where permitted, tool traces, stdout/stderr, and exit status;
- scoring rubric/version, raw scores, adjudication, and exclusions;
- token/compute/time/cost usage and unknown-cost flags;
- deviations, incidents, and operator notes.

Do not place credentials, private user data, or secrets in records. Keep raw artifacts access-controlled when publication would expose sensitive data.

## 9. Analysis and claims

Distinguish direct observations, computed metrics, interpretations, and hypotheses. Report model-only and framework results separately. Compare framework and direct-model conditions only when their resource and information differences are disclosed. Preserve negative, null, mixed, and failed results.

No universal ranking, capability claim, or claim of general improvement follows from a small screening sample. Claims are scoped to exact versions, tasks, configurations, and environments tested.

## 10. Status and next gate

This is a design draft only. No inventory has yet been verified as runnable, no task matrix has been frozen, no live model or agent-framework execution has occurred under this protocol, and no study result exists.

The next gate is an implementation and environment-validation spike: one local model, one direct inference path, one workflow-style framework, and one sandboxed task-executing agent. It must produce a complete provenance record and enforce limits before the broader inventory is expanded.
