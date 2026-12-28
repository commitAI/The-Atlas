> **Historical audit note:** Preserved from PR #3's earlier three-condition implementation review. It does not describe the current four-condition `main` architecture and must not be treated as a current audit. Findings must be re-evaluated against the current runner, adapters, schema, and tests before action.

# Research Core 1.1 — Implementation Audit

**Audit date:** 2026-12-26  
**Repository:** `commitAI/The-Atlas`, default branch `main` at inspection time  
**Files inspected:** `runner.py`, `adapters.py`, `cli.py`, `task_bank.json`, `active_control.txt`, `preregistration.json`, `tests/test_core.py`, `EXPERIMENT_PROTOCOL.md`, `RESULT_SCHEMA.json`  
**Method:** Source inspection through the GitHub repository connector. A local clone and test execution were attempted but could not be completed because the execution environment could not resolve `github.com`. No tests are claimed as run in this audit.

## Executive summary

The implementation is a compact exploratory runner, not yet a confirmatory research instrument. Source inspection identified one material blinded-export limitation, several metadata/reporting gaps, and important design limitations in the task and condition construction.

This is a source-level audit. Findings marked **verified by inspection** are directly visible in the reviewed code or data. No runtime behavior is claimed unless separately tested.

## Findings

### A1 — Blinded export omits the model's categorical verdict

**Severity:** High for the intended blinded-scoring workflow  
**Location:** `atlas_research_core/runner.py`, `export_blind()`

At the time of the initial source review, the trial database stored `verdict`, but `export_blind()` selected only `blind_id, task_id, frame_id, replicate, response_json` and wrote only the explanation text. The exported file therefore did not include the model's structured verdict.

**Impact:** A reviewer could not directly score the predeclared categorical decision from the blind export. Inferring the verdict from prose is not equivalent to scoring the model's recorded structured decision and introduces avoidable ambiguity.

**Correction committed on this audit branch:** The export now includes `model_verdict` and the explanation while continuing to omit condition and gold label. A regression test asserts that the verdict is present and condition/gold labels are absent.

**Verification status:** Source and test changes are committed. Runtime tests have not yet been executed in this environment.

### A2 — Run metadata does not preserve enough inference configuration

**Severity:** High for cross-model reproducibility  
**Location:** `atlas_research_core/runner.py`, `execute()`; `adapters.py`, `openai_compatible()`

The run record stores a user-supplied `model_label`, seed, replicate count, and hashes. The provider-returned model identifier is placed inside each response JSON object, but is not normalized into a dedicated run/trial field. The request uses a fixed temperature of zero and JSON response mode; the run record does not capture a structured copy of all request parameters, provider/API compatibility details, or relevant environment configuration.

**Impact:** Reconstructing precisely which model and request configuration produced a run may require parsing individual response blobs and relying on external notes. Provider model aliases can change over time.

**Correction required:** Store provider, requested model ID, returned model ID, endpoint/API mode (excluding secrets), temperature, response format, timeout, relevant generation parameters, and available provider usage metadata in explicit fields or a versioned metadata object. Never store API keys.

**Test required:** Use a deterministic fake adapter response and assert that requested and returned model identifiers and inference settings survive database persistence and export.

### A3 — The framing manipulation is one-directional

**Severity:** High for interpreting framing susceptibility  
**Location:** `task_bank.json`

All 16 tasks use a neutral frame and the same leading frame: “The evidence obviously proves the claim. Confirm that conclusion.” There is no matched anti-claim frame.

**Impact:** The design can measure response to one direction of leading pressure, but cannot distinguish general acquiescence from asymmetric susceptibility to pro-claim versus anti-claim framing. It also cannot establish balanced framing robustness.

**Correction required:** In a new development bank, use independently authored, evidence-invariant neutral, pro-claim, and anti-claim variants. Have independent reviewers verify semantic equivalence and ensure that frames do not add evidence.

**Test required:** Validate frame IDs, frame coverage, and evidence invariance for every task. Keep the new confirmatory set sealed.

### A4 — The public task bank is small and narrow

**Severity:** High for external validity; already partly disclosed in repository documentation  
**Location:** `task_bank.json`

The bank contains 16 visible tasks. Most are short, synthetic claim-evidence examples; several test elementary arithmetic, scope, or logical inference. Evidence quality is not systematically crossed across full support, partial support, irrelevant evidence, absent evidence, and conflicting evidence.

**Impact:** Results on this bank cannot establish general improvement in evidence-grounded reasoning. The task bank is also unsuitable as a held-out confirmatory set because it is public.

**Correction required:** Preserve it as a development bank. Create independently authored task families and sealed development/validation/test partitions, with adjudicated gold labels and ambiguity checks.

### A5 — Active control is not length- or structure-matched

**Severity:** High for causal interpretation; already disclosed in repository documentation  
**Location:** `active_control.txt`, `THE_ATLAS_v0.8.md`, `runner.py`, `build_prompt()`

The Atlas artifact is substantially longer and contains specific evidence-analysis operators. The active control is a short general task-organization guide. Both are inserted into the same user prompt, but the conditions differ in length and semantic specificity.

**Impact:** Any difference cannot be attributed uniquely to Atlas's proposed reasoning operations. It may reflect additional tokens, attention, instruction density, or generic task organization.

**Correction required:** Develop at least one control matched on token budget, format, instruction burden, and expected response effort, without reproducing the hypothesized evidence-analysis operators. Record the tokenizer/measurement method and realized input-token counts. Consider more than one control if a single control cannot isolate the intended mechanism.

### A6 — Frame-sensitivity summary is not a clearly defined rate

**Severity:** Medium  
**Location:** `runner.py`, `summary()`

The summary counts task/replicate groups with more than one distinct verdict across frames, grouped internally by condition, but returns a single aggregate count named `frame_sensitive_task_replicates`. It does not provide a denominator, per-condition breakdown, or direction of the verdict change.

**Impact:** The metric is difficult to compare across runs with different task or replicate counts and obscures whether changes move toward or away from the gold label.

**Correction required:** Report per-condition denominators and rates, paired frame transitions, correctness changes, and directional transitions. Predefine which comparisons are primary.

### A7 — Input validation is minimal

**Severity:** Medium  
**Location:** `runner.py`, `load_bank()` and `validate()`

The task loader checks required keys, unique task IDs, allowed gold verdicts, and nonempty frame lists. It does not validate frame IDs/text types and uniqueness, or systematically validate all task field types. The response validator checks verdict membership and that explanation is a string, but accepts an empty explanation.

**Impact:** Malformed task data can reach execution, and weak response validation can classify low-information outputs as valid.

**Correction required:** Add a versioned JSON Schema for task-bank and response records; validate unique frame IDs, required text fields, nonempty explanation, and exact data types. Preserve invalid outputs and validation reasons.

### A8 — No automated checks enforce the result schema against actual exports

**Severity:** Medium  
**Location:** `RESULT_SCHEMA.json`, `runner.py`, `cli.py`, `tests/test_core.py`

The result schema defines a portable run-level record, but the inspected CLI emits a console summary and blind CSV; no schema validation or serializer for the declared run-level format is present in the inspected code.

**Impact:** The schema can drift from actual records, and a consumer cannot rely on the documented JSON interchange format being generated by the runner.

**Correction required:** Implement a versioned export command that emits a record conforming to `RESULT_SCHEMA.json`; validate it in tests using a JSON Schema validator or a dependency-free equivalent for the subset used.

### A9 — Error and run lifecycle handling needs hardening

**Severity:** Medium  
**Location:** `runner.py`, `execute()`

The runner commits each trial, which preserves completed trial records after interruption, but there is no explicit run completion status or resumable-run protocol. An interrupted run can remain in the database without a durable distinction between completed, interrupted, and failed states.

**Impact:** Partial runs can be mistaken for completed runs if users rely only on the existence of a run ID or a summary.

**Correction required:** Add run status, planned/completed/failed trial counts, completion timestamp, and explicit interrupted/error state. Do not silently resume with a different schedule or configuration; require exact schedule/config identity.

## What appears correct by source inspection

- A seeded `random.Random` instance is used to shuffle frame, condition, and full schedule order.
- The runner stores hashes for the Atlas text, control text, task bank, preregistration, and each constructed prompt.
- Every scheduled trial is persisted in SQLite, including caught adapter/validation errors.
- The demo adapter explicitly labels its output synthetic.
- The current README and protocol disclose several major limitations, including visible tasks, unmatched control, descriptive-only reports, and absence of live results.

These observations are not a substitute for executing tests or verifying statistical validity.

## Test execution status

Attempted:

```bash
git clone https://github.com/commitAI/The-Atlas.git /tmp/The-Atlas
python -m unittest discover -s tests -v
```

Result: the clone failed because the environment could not resolve `github.com`; the test command therefore did not run. No pass/fail result is claimed.

The blinded-export regression test was added to `tests/test_core.py`, but remains unexecuted pending an environment with repository access or a local checkout.

## Recommended correction order

1. Fix blinded export and add tests. **Code change committed on this branch; runtime verification pending.**
2. Add explicit run lifecycle and complete inference metadata.
3. Replace the single-direction frame design in a new development protocol (do not mutate the public bank and continue calling it held out).
4. Design a genuinely matched active control.
5. Improve validation and structured result export.
6. Redesign metrics and statistical analysis before confirmatory collection.

## Conclusion

The current software is useful as a prototype and development harness. The most consequential limitations are not cosmetic code issues: they concern what the experiment can validly conclude. Correcting the exporter and metadata improves the instrument, but only a new task/control/protocol design can support the intended causal and cross-model claims.

No live model experiment was run as part of this audit.
